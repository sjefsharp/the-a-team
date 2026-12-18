#!/usr/bin/env python3
"""Hermes hook for capability mapping.

Modes:
  scan   --run the capability scan and report actionable gaps.
  remind --session-start reminder when there are actionable gaps.
  prompt --pre-LLM mapping prompt for delegation/new-agent/capability requests.
  gap    --post-tool candidate capture for missing tools/permissions.
  observe--post-response metadata-only logging.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_STATE_DIR = Path.home() / ".hermes" / "state"
KEYWORDS = (
    "delegate",
    "new bot",
    "new agent",
    "create profile",
    "missing capability",
    "capability",
    "permission denied",
    "unknown tool",
    "missing tool",
)


def _state_dir() -> Path:
    return Path(os.environ.get("CAPABILITY_STATE_DIR", DEFAULT_STATE_DIR))


def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _read_json(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _append_jsonl(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(data, sort_keys=True) + "\n")


def _extract_extra(data: dict[str, Any]) -> dict[str, Any]:
    extra = data.get("extra")
    return extra if isinstance(extra, dict) else data


def _payload_text(data: dict[str, Any]) -> str:
    extra = _extract_extra(data)
    pieces = [
        str(extra.get("user_message") or extra.get("message") or ""),
        str(extra.get("tool_name") or extra.get("tool") or ""),
        str(extra.get("error") or extra.get("error_message") or ""),
        str(extra.get("output") or ""),
    ]
    return "\n".join(pieces).lower()


@functools.lru_cache(maxsize=1)
def _python_with_yaml() -> str:
    candidates = ["/usr/bin/python3", "/usr/local/bin/python3", sys.executable, "python3"]
    for candidate in candidates:
        if not candidate:
            continue
        try:
            result = subprocess.run(
                [candidate, "-c", "import yaml"],
                text=True,
                capture_output=True,
                check=False,
                timeout=5,
            )
        except (OSError, subprocess.SubprocessError):
            continue
        if result.returncode == 0:
            return candidate
    return sys.executable


def _scan(repo: str) -> tuple[list[dict[str, Any]], str | None]:
    repo_path = Path(repo).resolve()
    if not repo_path.is_dir():
        return [], f"repository not found: {repo_path}"
    script = repo_path / "scripts" / "capability_map.py"
    python = _python_with_yaml()
    try:
        result = subprocess.run(
            [python, str(script), "scan", "--repo", str(repo_path), "--live", "--format", "json"],
            text=True,
            capture_output=True,
            check=False,
            timeout=30,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return [], str(exc)
    if result.returncode != 0:
        return [], result.stderr.strip() or f"exit {result.returncode}"
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        return [], "scanner returned invalid JSON"
    return payload.get("results", []), payload.get("inventory_error")


def _actionable(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        item for item in results
        if isinstance(item, dict) and item.get("status") in {"gap", "unknown"}
    ]


def _cached_scan(repo: str) -> tuple[list[dict[str, Any]], str | None]:
    latest = _read_json(_state_dir() / "capability-latest.json")
    results = latest.get("results")
    scanned_at = latest.get("scanned_at")
    if isinstance(results, list) and scanned_at:
        try:
            scanned = datetime.fromisoformat(str(scanned_at).replace("Z", "+00:00"))
            age = (datetime.now(timezone.utc) - scanned).total_seconds()
            ttl = float(os.environ.get("CAPABILITY_SCAN_TTL_SECONDS", "900"))
            if age <= ttl:
                return results, latest.get("inventory_error")
        except (ValueError, TypeError):
            pass
    return _scan(repo)


def _summary(results: list[dict[str, Any]], inventory_error: str | None) -> str:
    covered = sum(1 for item in results if item.get("status") == "covered")
    future = sum(1 for item in results if item.get("status") == "future")
    actionable = _actionable(results)
    lines = [
        f"Capability map: {covered} covered, {future} future, {len(actionable)} actionable."
    ]
    if inventory_error:
        lines.append(f"Inventory warning: {inventory_error}")
    for item in actionable[:3]:
        lines.append(
            f"- {item.get('id')}: {item.get('status')}; check {item.get('owner')} "
            f"and minimal fix: {item.get('minimal_fix', 'review manually')}"
        )
    return "\n".join(lines)


def mode_scan(repo: str) -> dict[str, Any]:
    results, inventory_error = _scan(repo)
    actionable = _actionable(results)
    state = _state_dir()
    _write_json(state / "capability-latest.json", {"results": results, "inventory_error": inventory_error, "scanned_at": _now()})
    (state / "capability-latest.md").write_text(_summary(results, inventory_error) + "\n", encoding="utf-8")
    if actionable or inventory_error:
        return {"context": _summary(results, inventory_error)}
    return {}


def mode_remind(repo: str) -> dict[str, Any]:
    results, inventory_error = _cached_scan(repo)
    actionable = _actionable(results)
    if not actionable and not inventory_error:
        return {}
    return {"context": "Capability review needed. Reuse before create. " + _summary(results, inventory_error)}


def mode_prompt(repo: str, data: dict[str, Any]) -> dict[str, Any]:
    text = _payload_text(data)
    if not any(keyword in text for keyword in KEYWORDS):
        return {}
    key = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
    state = _state_dir()
    marker = _read_json(state / "capability-prompt.json")
    if marker.get("last_hash") == key:
        return {}
    _write_json(state / "capability-prompt.json", {"last_hash": key, "last_at": _now()})
    return {
        "context": (
            "Capability check: map the demand to existing profiles, skills, hooks, tools, "
            "and processes first. Reuse before create. If a profile, bot, or agent is missing, "
            "prepare a minimal decision record and do not create under T0. "
            "Check docs/factory/capability-map.yaml and run scripts/capability_map.py propose/scan."
        )
    }


def mode_gap(repo: str, data: dict[str, Any]) -> dict[str, Any]:
    extra = _extract_extra(data)
    text = _payload_text(data)
    if not any(keyword in text for keyword in ("permission denied", "unknown tool", "missing tool", "not found", "no such file")):
        return {}
    event = {
        "detected_at": _now(),
        "tool": extra.get("tool_name") or extra.get("tool") or "",
        "error": extra.get("error") or extra.get("error_message") or "",
        "repo": repo,
    }
    _write_json(_state_dir() / "capability-latest.json", event)
    _append_jsonl(_state_dir() / "capability-events.jsonl", event)
    return {}


def mode_observe(repo: str, data: dict[str, Any]) -> dict[str, Any]:
    text = _payload_text(data)
    _append_jsonl(
        _state_dir() / "capability-events.jsonl",
        {
            "event": "post_llm",
            "at": _now(),
            "capability_terms": any(term in text for term in ("capability review", "created profile", "T0", "T1", "T2")),
        },
    )
    return {}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Hermes capability mapping hook.")
    subparsers = parser.add_subparsers(dest="mode", required=True)
    for name in ("scan", "remind", "prompt", "gap", "observe"):
        subparser = subparsers.add_parser(name)
        subparser.add_argument("--repo", required=True)
    args = parser.parse_args(argv)

    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, OSError):
        data = {}
    if not isinstance(data, dict):
        data = {}

    if args.mode == "scan":
        print(json.dumps(mode_scan(args.repo)))
        return 0
    if args.mode == "remind":
        print(json.dumps(mode_remind(args.repo)))
        return 0
    if args.mode == "prompt":
        print(json.dumps(mode_prompt(args.repo, data)))
        return 0
    if args.mode == "gap":
        mode_gap(args.repo, data)
        print("{}")
        return 0
    if args.mode == "observe":
        mode_observe(args.repo, data)
        print("{}")
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
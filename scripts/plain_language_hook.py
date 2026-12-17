#!/usr/bin/env python3
"""Communication contract, response linting, and correction hook.

Modes:
  contract       Inject a compact communication contract on the first call of a
                 user turn; add a next-turn correction for high-severity findings.
  lint           Lint an assistant response from the hook payload and write a report.
  file-lint      Lint a human-facing file path from the hook payload.
  session-start  Record a session-start event.
  session-end    Record a session-end event.

Fail open: a hook error should not block the model call. The local report is the
source of truth; events contain counts and rule names, not raw response text.
"""

from __future__ import annotations

import fcntl
import json
import os
import subprocess
import sys
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator


HERMES_HOME = Path(os.environ.get("HERMES_HOME", Path.home() / ".hermes"))
STATE_DIR = Path(os.environ.get("PLAIN_LANGUAGE_STATE_DIR", HERMES_HOME / "state"))
STATE = STATE_DIR / "plain-language-enforcement.json"
LOCK = STATE_DIR / "plain-language-enforcement.lock"
EVENTS = STATE_DIR / "plain-language-events.jsonl"
LATEST_JSON = STATE_DIR / "plain-language" / "latest.json"
LATEST_MD = STATE_DIR / "plain-language" / "latest.md"
MAX_CORRECTIONS = 2

CONTRACT = (
    "COMMUNICATION CONTRACT: Lead with the bottom line. Use plain language, active voice, "
    "short paragraphs, concrete terms, and one main ask or next step. For instructions, task "
    "lists, and follow-ups, use a short numbered next-action list, usually 1-3 items, with "
    "explicit timing when relevant. Avoid AI-isms, filler, unsolicited reassurance, sycophancy, "
    "and fabricated citations. Use structured, one-next-step communication as a clarity default, "
    "not as a diagnosis or a label; do not infer ADHD or any condition. If the user prefers a "
    "different style, follow that. Verify sources; if something is unverified, say so."
)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _payload(data: dict[str, Any]) -> dict[str, Any]:
    payload = data.get("extra") if isinstance(data.get("extra"), dict) else {}
    for key in (
        "turn_id",
        "user_message",
        "conversation_history",
        "assistant_response",
        "is_first_turn",
        "platform",
        "model",
        "args",
        "tool_args",
        "path",
        "filePath",
    ):
        if key in data:
            payload[key] = data[key]
    return payload


def _turn_key(payload: dict[str, Any]) -> str:
    turn_id = payload.get("turn_id")
    if turn_id:
        return str(turn_id)
    message = str(payload.get("user_message") or "")
    import hashlib

    return "msg:" + hashlib.sha256(message.encode("utf-8")).hexdigest()[:24]


def _text_content(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and isinstance(item.get("text"), str):
                parts.append(item["text"])
        return "\n".join(parts)
    return ""


def _last_assistant(history: Any) -> str:
    if not isinstance(history, list):
        return ""
    for message in reversed(history):
        if isinstance(message, dict) and message.get("role") == "assistant":
            return _text_content(message.get("content"))
    return ""


def _response_text(payload: dict[str, Any]) -> str:
    return _text_content(payload.get("assistant_response")) or _last_assistant(
        payload.get("conversation_history")
    )


@contextmanager
def _locked() -> Iterator[None]:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    with LOCK.open("a+") as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock.fileno(), fcntl.LOCK_UN)


def _read_state() -> dict[str, Any]:
    try:
        data = json.loads(STATE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    data.setdefault("last_turn_id", None)
    data.setdefault("corrections", 0)
    data.setdefault("max_corrections", MAX_CORRECTIONS)
    return data


def _write_state(state: dict[str, Any]) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, STATE)


def _event(event: str, **fields: Any) -> None:
    EVENTS.parent.mkdir(parents=True, exist_ok=True)
    with EVENTS.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps({"ts": _now(), "event": event, **fields}, ensure_ascii=False) + "\n")


def _linter(repo: Path) -> Path:
    candidate = repo / "scripts" / "text_lint.py"
    if candidate.is_file():
        return candidate
    fallback = Path(__file__).resolve().parent / "text_lint.py"
    if fallback.is_file():
        return fallback
    return candidate


def _run_linter(repo: Path, text: str) -> tuple[dict[str, Any] | None, str]:
    linter = _linter(repo)
    if not linter.is_file():
        return None, f"text_lint.py not found: {linter}"
    try:
        result = subprocess.run(
            [sys.executable, str(linter), "--stdin", "--format", "json"],
            input=text,
            text=True,
            capture_output=True,
            check=False,
            timeout=20,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return None, str(exc)
    if result.returncode not in (0, 1):
        return None, result.stderr.strip() or f"linter exited {result.returncode}"
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        return None, result.stderr.strip() or "invalid linter JSON"
    if not isinstance(payload, dict):
        return None, "linter JSON is not an object"
    return payload, ""


def _write_report(source: str, payload: dict[str, Any], repo: Path) -> None:
    LATEST_JSON.parent.mkdir(parents=True, exist_ok=True)
    report = {
        "ts": _now(),
        "source": source,
        "repo": str(repo),
        "status": payload.get("status", "unknown"),
        "count": payload.get("count", 0),
        "findings": payload.get("findings", []),
    }
    LATEST_JSON.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Plain-language report",
        "",
        f"**Source:** {source}",
        f"**Status:** {report['status']}",
        f"**Findings:** {report['count']}",
        "",
        "| Severity | Rule | Line | Message |",
        "| --- | --- | --- | --- |",
    ]
    for finding in report["findings"]:
        line = str(finding.get("line") if finding.get("line") is not None else "-")
        message = str(finding.get("message", "")).replace("|", "\\|")
        lines.append(f"| {finding.get('severity', 'warning')} | {finding.get('rule', '')} | {line} | {message} |")
    LATEST_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Events stay metadata-only.
    _event(
        "lint",
        source=source,
        status=report["status"],
        count=report["count"],
        rules=sorted({str(f.get("rule", "")) for f in report["findings"] if f.get("rule")}),
        severities=sorted({str(f.get("severity", "")) for f in report["findings"] if f.get("severity")}),
    )


def _contract_context(correction: str) -> str:
    return json.dumps({"context": CONTRACT + correction}, ensure_ascii=False) + "\n"


def _mode_contract(payload: dict[str, Any], repo: Path) -> None:
    turn_id = _turn_key(payload)
    correction = ""
    try:
        with _locked():
            state = _read_state()
            if state.get("last_turn_id") == turn_id:
                return
            state["last_turn_id"] = turn_id

            last = _last_assistant(payload.get("conversation_history"))
            if last:
                lint_payload, error = _run_linter(repo, last)
                if lint_payload is not None:
                    findings = lint_payload.get("findings", [])
                    high = any(f.get("severity") == "high" for f in findings)
                    if high and int(state.get("corrections", 0)) < int(state.get("max_corrections", MAX_CORRECTIONS)):
                        state["corrections"] = int(state.get("corrections", 0)) + 1
                        correction = (
                            "\n\nCORRECTION: The previous response contained high-severity language "
                            "findings. Rewrite it with plain language, one clear main ask or next "
                            "step, and no fabricated citations. If the remaining issue is only a "
                            "style warning, keep the substance and fix the highest-risk pattern."
                        )
                        _event(
                            "correction",
                            turn_id=turn_id,
                            correction_index=state["corrections"],
                            previous_chars=len(last),
                            high_findings=len(findings),
                        )
                    else:
                        _event(
                            "correction_skipped",
                            turn_id=turn_id,
                            reason="no_high_severity_or_cap_reached",
                            corrections=state["corrections"],
                        )
                elif error:
                    _event("lint_error", turn_id=turn_id, error=error[:200])
            _write_state(state)
    except Exception:
        # Fail open for the instruction; logging is best effort.
        return

    sys.stdout.write(_contract_context(correction))


def _mode_lint(payload: dict[str, Any], repo: Path) -> None:
    text = _response_text(payload)
    if not text:
        return
    lint_payload, error = _run_linter(repo, text)
    if lint_payload is None:
        _event("lint_error", source="response", error=error[:200])
        return
    _write_report("response", lint_payload, repo)


def _mode_file_lint(payload: dict[str, Any], repo: Path) -> None:
    args = payload.get("args") if isinstance(payload.get("args"), dict) else {}
    tool_args = payload.get("tool_args") if isinstance(payload.get("tool_args"), dict) else {}
    source = args if args else tool_args
    path = source.get("path") or source.get("filePath") or payload.get("path") or payload.get("filePath")
    if not path:
        return
    file_path = Path(str(path))
    if not file_path.is_absolute():
        file_path = repo / file_path
    if file_path.suffix.lower() not in {".md", ".markdown", ".txt"}:
        return
    if not file_path.is_file():
        return
    try:
        text = file_path.read_text(encoding="utf-8")
    except OSError:
        return
    lint_payload, error = _run_linter(repo, text)
    if lint_payload is None:
        _event("lint_error", source="file", error=error[:200])
        return
    _write_report("file:" + str(file_path), lint_payload, repo)


def _mode_session(event: str, repo: Path) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    target = STATE_DIR / f"plain-language-{event}.json"
    target.write_text(
        json.dumps({"ts": _now(), "event": event, "repo": str(repo)}, indent=2) + "\n",
        encoding="utf-8",
    )
    _event(event, repo=str(repo))


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Plain-language communication hook")
    parser.add_argument(
        "mode",
        nargs="?",
        default=None,
        help="contract|lint|file-lint|session-start|session-end",
    )
    parser.add_argument("--repo", default=None, help="repository root")
    args = parser.parse_args()

    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, OSError):
        return
    if not isinstance(data, dict):
        return

    mode = args.mode or str(data.get("mode") or data.get("hook") or "contract")
    repo = Path(args.repo).resolve() if args.repo else Path(
        os.environ.get("PLAIN_LANGUAGE_REPO") or Path.cwd()
    )
    payload = _payload(data)

    try:
        if mode == "lint":
            _mode_lint(payload, repo)
        elif mode == "file-lint":
            _mode_file_lint(payload, repo)
        elif mode == "session-start":
            _mode_session("session-start", repo)
        elif mode == "session-end":
            _mode_session("session-end", repo)
        else:
            _mode_contract(payload, repo)
    except Exception:
        # Fail open; do not block the model call.
        return


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""Capability registry, scanner, and proposal tool for Hermes.

The registry is canonical. The markdown file is generated. `scan` can use live
Hermes CLI output when --live is passed; otherwise it reports registry state.
It never creates profiles by itself.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml


AUTONOMY_LEVELS = {"T0", "T1", "T2"}
CAPABILITY_STATUSES = {"covered", "gap", "future", "blocked-high-risk", "unknown"}
ASSET_PREFIXES = ("profile:", "skill:", "hook:", "tool:", "process:")


def _repo_path(repo: str | Path, relative: str) -> Path:
    return Path(repo).resolve() / relative


def _inside_repo(repo: str | Path, value: str | Path, label: str) -> Path:
    repo_path = Path(repo).resolve()
    candidate = Path(value).expanduser()
    if not candidate.is_absolute():
        candidate = repo_path / candidate
    resolved = candidate.resolve()
    try:
        resolved.relative_to(repo_path)
    except ValueError as exc:
        raise ValueError(f"{label} must be inside {repo_path}") from exc
    return resolved


def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _load_registry(repo: str | Path) -> dict[str, Any]:
    path = _repo_path(repo, "docs/factory/capability-map.yaml")
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"missing capability registry: {path}") from exc
    except yaml.YAMLError as exc:
        raise ValueError(f"invalid capability YAML: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("capability registry must be a mapping")
    return data


def _list_field(data: dict[str, Any], key: str) -> list[Any]:
    value = data.get(key)
    if not isinstance(value, list):
        raise ValueError(f"capability registry.{key} must be a list")
    return value


def _unique_names(items: list[Any], key: str, label: str) -> list[str]:
    seen: set[str] = set()
    errors: list[str] = []
    for item in items:
        if not isinstance(item, dict):
            errors.append(f"{label} entry must be a mapping")
            continue
        name = str(item.get(key) or "").strip()
        if not name:
            errors.append(f"{label} entry missing {key}")
            continue
        if name.lower() in seen:
            errors.append(f"duplicate {label}: {name}")
        seen.add(name.lower())
    return errors


def _validate_assets(capability: dict[str, Any], errors: list[str]) -> None:
    assets = capability.get("assets", [])
    if assets is None:
        assets = []
    if not isinstance(assets, list):
        errors.append(f"{capability.get('id', '<capability>')}: assets must be a list")
        return
    for asset in assets:
        text = str(asset)
        if not any(text.startswith(prefix) for prefix in ASSET_PREFIXES):
            errors.append(f"{capability.get('id', '<capability>')}: invalid asset prefix: {text}")


def _validate(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if str(data.get("autonomy") or "") not in AUTONOMY_LEVELS:
        errors.append("autonomy must be T0, T1, or T2")
    if not str(data.get("owner") or "").strip():
        errors.append("owner is required")

    for key in ("profiles", "skills", "hooks"):
        items = _list_field(data, key)
        name_key = "name"
        errors.extend(_unique_names(items, name_key, key))

    capabilities = _list_field(data, "capabilities")
    capability_ids: set[str] = set()
    for item in capabilities:
        if not isinstance(item, dict):
            errors.append("each capability must be a mapping")
            continue
        capability_id = str(item.get("id") or "").strip()
        if not capability_id:
            errors.append("capability missing id")
            continue
        if capability_id.lower() in capability_ids:
            errors.append(f"duplicate capability id: {capability_id}")
        capability_ids.add(capability_id.lower())
        if not str(item.get("name") or "").strip():
            errors.append(f"{capability_id}: missing name")
        if str(item.get("status") or "") not in CAPABILITY_STATUSES:
            errors.append(f"{capability_id}: invalid status")
        if not str(item.get("owner") or "").strip():
            errors.append(f"{capability_id}: missing owner")
        _validate_assets(item, errors)

    gaps = _list_field(data, "gaps")
    gap_ids: set[str] = set()
    for item in gaps:
        if not isinstance(item, dict):
            errors.append("each gap must be a mapping")
            continue
        gap_id = str(item.get("id") or "").strip()
        if not gap_id:
            errors.append("gap missing id")
            continue
        if gap_id.lower() in gap_ids:
            errors.append(f"duplicate gap id: {gap_id}")
        gap_ids.add(gap_id.lower())
        capability = str(item.get("capability") or "")
        if capability.lower() not in {c.lower() for c in capability_ids}:
            errors.append(f"{gap_id}: unknown capability {capability}")
        if str(item.get("autonomy") or "") not in AUTONOMY_LEVELS:
            errors.append(f"{gap_id}: invalid autonomy")
        if not str(item.get("approval") or "").strip():
            errors.append(f"{gap_id}: missing approval")

    if not isinstance(data.get("decisions", []), list):
        errors.append("decisions must be a list")
    return errors


def _format_assets(assets: Any) -> str:
    if not assets:
        return "none"
    return ", ".join(str(asset) for asset in assets)


def generate_markdown(data: dict[str, Any]) -> str:
    lines = [
        "# Capability Map",
        "",
        "Generated from `docs/factory/capability-map.yaml`. Do not edit this file directly.",
        "",
        f"**Autonomy:** {data.get('autonomy', 'T0')}  ",
        f"**Owner:** {data.get('owner', '')}  ",
        f"**Last scan:** {data.get('last_scan', '')}  ",
        f"**Next review:** {data.get('next_review', '')}",
        "",
        "## Profiles",
        "",
        "| Profile | Role | Status |",
        "| --- | --- | --- |",
    ]
    for item in data.get("profiles", []):
        if isinstance(item, dict):
            lines.append(f"| {item.get('name', '')} | {item.get('role', '')} | {item.get('status', '')} |")
    lines.extend(["", "## Skills", "", "| Skill | Status |", "| --- | --- |"])
    for item in data.get("skills", []):
        if isinstance(item, dict):
            lines.append(f"| {item.get('name', '')} | {item.get('status', '')} |")
    lines.extend(["", "## Hooks", "", "| Hook | Status |", "| --- | --- |"])
    for item in data.get("hooks", []):
        if isinstance(item, dict):
            lines.append(f"| {item.get('name', '')} | {item.get('status', '')} |")

    lines.extend(["", "## Capabilities", "", "| ID | Name | Status | Assets | Minimal fix | Owner |", "| --- | --- | --- | --- | --- | --- |"])
    for item in data.get("capabilities", []):
        if not isinstance(item, dict):
            continue
        lines.append(
            f"| {item.get('id', '')} | {item.get('name', '')} | {item.get('status', '')} | "
            f"{_format_assets(item.get('assets', []))} | {item.get('minimal_fix', '')} | {item.get('owner', '')} |"
        )

    lines.extend(["", "## Gaps", "", "| ID | Capability | Status | Minimal fix | Autonomy | Approval | Owner |", "| --- | --- | --- | --- | --- | --- | --- |"])
    for item in data.get("gaps", []):
        if not isinstance(item, dict):
            continue
        lines.append(
            f"| {item.get('id', '')} | {item.get('capability', '')} | {item.get('status', '')} | "
            f"{item.get('minimal_fix', '')} | {item.get('autonomy', '')} | {item.get('approval', '')} | {item.get('owner', '')} |"
        )

    lines.extend(["", "## Decisions", ""])
    decisions = data.get("decisions", [])
    if not decisions:
        lines.append("No decisions recorded.")
    else:
        for decision in decisions:
            if isinstance(decision, dict):
                lines.append(
                    f"- {decision.get('date', '')} — {decision.get('decision', '')} "
                    f"(by {decision.get('approved_by', '')})"
                )
    return "\n".join(lines).rstrip() + "\n"


def validate(repo: str | Path) -> list[str]:
    data = _load_registry(repo)
    errors = _validate(data)
    generated_path = _repo_path(repo, "docs/factory/capability-map.md")
    try:
        current = generated_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        errors.append(f"missing generated file: {generated_path.relative_to(Path(repo).resolve())}")
        return errors
    if current != generate_markdown(data):
        errors.append("generated file is stale; run: python3 scripts/capability_map.py generate --repo .")
    return errors


def generate(repo: str | Path) -> int:
    data = _load_registry(repo)
    errors = _validate(data)
    if errors:
        for error in errors:
            print(f"capability lint: {error}", file=sys.stderr)
        return 1
    output = generate_markdown(data)
    path = _repo_path(repo, "docs/factory/capability-map.md")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(output, encoding="utf-8")
    print(f"generated {path.relative_to(Path(repo).resolve())}")
    return 0


def _hermes_output(args: list[str]) -> tuple[str, str | None]:
    try:
        result = subprocess.run(
            ["hermes", *args],
            text=True,
            capture_output=True,
            check=False,
            timeout=20,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return "", str(exc)
    if result.returncode != 0:
        return "", result.stderr.strip() or f"exit {result.returncode}"
    return result.stdout, None


def live_inventory(repo: str | Path) -> tuple[dict[str, set[str]], str | None]:
    profiles, profiles_error = _hermes_output(["profile", "list"])
    skills, skills_error = _hermes_output(["skills", "list"])
    hooks, hooks_error = _hermes_output(["hooks", "list"])
    errors = [error for error in (profiles_error, skills_error, hooks_error) if error]

    skill_names = set(skills.splitlines())
    roots = [
        Path(repo).resolve() / "skills",
        Path.home() / ".hermes" / "team-skills",
        Path.home() / ".hermes" / "skills",
    ]
    for profile in Path.home().glob(".hermes/profiles/*"):
        roots.append(profile / "skills")
    for root in roots:
        if root.is_dir():
            skill_names.update(path.parent.name for path in root.glob("*/SKILL.md"))

    inventory = {
        "profiles": set(profiles.splitlines()),
        "skills": skill_names,
        "hooks": set(hooks.splitlines()),
    }
    return inventory, "; ".join(errors) if errors else None


def _asset_present(asset: str, inventory: dict[str, set[str]]) -> bool | None:
    if asset.startswith("profile:"):
        name = asset.split(":", 1)[1]
        return any(name in line for line in inventory["profiles"])
    if asset.startswith("skill:"):
        name = asset.split(":", 1)[1]
        return any(name in line for line in inventory["skills"])
    if asset.startswith("hook:"):
        name = asset.split(":", 1)[1]
        return any(name in line for line in inventory["hooks"])
    return None


def scan(repo: str | Path, live: bool = False) -> tuple[list[dict[str, Any]], str | None]:
    data = _load_registry(repo)
    errors = _validate(data)
    if errors:
        return [{"id": "<registry>", "status": "error", "errors": errors} for error in errors], None

    inventory: dict[str, set[str]] = {"profiles": set(), "skills": set(), "hooks": set()}
    inventory_error: str | None = None
    if live:
        inventory, inventory_error = live_inventory(repo)

    results: list[dict[str, Any]] = []
    for item in data.get("capabilities", []):
        if not isinstance(item, dict):
            continue
        capability_id = str(item.get("id", ""))
        missing: list[str] = []
        manual: list[str] = []
        for asset in item.get("assets", []):
            asset_text = str(asset)
            if not live:
                manual.append(asset_text)
                continue
            present = _asset_present(asset_text, inventory)
            if present is False:
                missing.append(asset_text)
            elif present is None:
                manual.append(asset_text)
        status = str(item.get("status", "unknown"))
        if status == "covered" and missing:
            status = "gap"
        elif status == "covered" and live and inventory_error:
            status = "unknown"
        results.append(
            {
                "id": capability_id,
                "name": item.get("name", ""),
                "status": status,
                "registry_status": item.get("status", ""),
                "missing": missing,
                "manual": manual,
                "owner": item.get("owner", ""),
                "minimal_fix": item.get("minimal_fix", ""),
                "inventory_error": inventory_error,
            }
        )
    return results, inventory_error


def _markdown_scan(results: list[dict[str, Any]], inventory_error: str | None) -> str:
    lines = ["# Capability Scan", ""]
    if inventory_error:
        lines.extend([f"Inventory warning: {inventory_error}", ""])
    lines.extend(["| ID | Status | Missing | Manual | Owner |", "| --- | --- | --- | --- | --- |"])
    for item in results:
        lines.append(
            f"| {item.get('id', '')} | {item.get('status', '')} | "
            f"{_format_assets(item.get('missing', []))} | {_format_assets(item.get('manual', []))} | "
            f"{item.get('owner', '')} |"
        )
    return "\n".join(lines) + "\n"


def propose(repo: str | Path, demand: str, capability_id: str | None = None) -> dict[str, Any]:
    data = _load_registry(repo)
    errors = _validate(data)
    if errors:
        return {"status": "error", "errors": errors}

    capabilities = {str(item.get("id", "")): item for item in data.get("capabilities", []) if isinstance(item, dict)}
    selected = capability_id
    if not selected:
        lowered = demand.lower()
        keywords = {
            "web-pilot": ["web", "frontend", "website"],
            "production-deployment": ["production", "deploy", "release"],
            "software-engineering": ["build", "implement", "code"],
            "architecture": ["design", "architecture", "adr"],
            "independent-review": ["review", "acceptance"],
            "platform-cicd": ["CI", "infrastructure", "deploy"],
            "factory-governance": ["AGENTS", "template", "ownership"],
            "communication": ["communication", "style", "clarity"],
            "ddd-ubiquitous-language": ["DDD", "ubiquitous", "glossary"],
            "documentation-drift": ["documentation", "drift", "docs"],
        }
        for capability_id, words in keywords.items():
            if any(word.lower() in lowered for word in words):
                selected = capability_id
                break

    if not selected or selected not in capabilities:
        return {
            "status": "unmapped",
            "demand": demand,
            "next_action": "Review manually and add a capability or gap record.",
        }

    item = capabilities[selected]
    proposal_id = hashlib.sha256(f"{selected}:{demand}".encode("utf-8")).hexdigest()[:12]
    return {
        "status": "proposed",
        "proposal_id": proposal_id,
        "demand": demand,
        "capability": selected,
        "capability_name": item.get("name", ""),
        "registry_status": item.get("status", ""),
        "assets": item.get("assets", []),
        "gap_type": item.get("gap_type", "none"),
        "minimal_fix": item.get("minimal_fix", ""),
        "risk": "high" if selected == "production-deployment" else "medium",
        "autonomy": str(data.get("autonomy", "T0")),
        "creation_allowed": str(data.get("autonomy", "T0")) == "T1" and item.get("status") not in {"future", "blocked-high-risk"},
        "approval": "human" if selected == "production-deployment" or str(data.get("autonomy", "T0")) != "T1" else "owner-notice",
        "owner": item.get("owner", ""),
        "next_action": "Review the proposal; do not create a profile under T0.",
        "rollback": "Archive/delete any created profile, remove aliases/hooks, and update the registry.",
        "created_at": _now(),
    }


def register(repo: str | Path, proposal_path: str, apply: bool, approved_by: str) -> int:
    path = _repo_path(repo, proposal_path)
    try:
        proposal = json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"capability lint: cannot read proposal: {exc}", file=sys.stderr)
        return 2
    if not isinstance(proposal, dict) or proposal.get("status") != "proposed":
        print("capability lint: proposal must have status 'proposed'", file=sys.stderr)
        return 1
    if proposal.get("creation_allowed") and not approved_by:
        print("capability lint: creation requires --approved-by", file=sys.stderr)
        return 1

    registry_path = _repo_path(repo, "docs/factory/capability-map.yaml")
    try:
        data = yaml.safe_load(registry_path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        print(f"capability lint: cannot read registry: {exc}", file=sys.stderr)
        return 2
    if not isinstance(data, dict):
        print("capability lint: registry is not a mapping", file=sys.stderr)
        return 1
    errors = _validate(data)
    if errors:
        for error in errors:
            print(f"capability lint: {error}", file=sys.stderr)
        return 1

    decision = {
        "date": _now()[:10],
        "proposal_id": proposal.get("proposal_id", ""),
        "capability": proposal.get("capability", ""),
        "decision": "approved" if proposal.get("creation_allowed") else "proposal-recorded",
        "approved_by": approved_by,
        "autonomy": proposal.get("autonomy", ""),
        "next_action": proposal.get("next_action", ""),
    }
    if not apply:
        print(json.dumps({"status": "dry-run", "decision": decision}, indent=2))
        return 0

    backup = registry_path.with_suffix(f".yaml.bak-{datetime.now().strftime('%Y%m%dT%H%M%SZ')}")
    backup.write_text(registry_path.read_text(encoding="utf-8"), encoding="utf-8")
    decisions = data.get("decisions", [])
    if not isinstance(decisions, list):
        decisions = []
    decisions.append(decision)
    data["decisions"] = decisions
    registry_path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    print(f"registered {decision['proposal_id']}; backup: {backup.name}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Manage the Hermes capability registry.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate_parser = subparsers.add_parser("validate")
    validate_parser.add_argument("--repo", default=".")

    generate_parser = subparsers.add_parser("generate")
    generate_parser.add_argument("--repo", default=".")

    scan_parser = subparsers.add_parser("scan")
    scan_parser.add_argument("--repo", default=".")
    scan_parser.add_argument("--format", choices=["json", "md"], default="json")
    scan_parser.add_argument("--live", action="store_true")
    scan_parser.add_argument("--offline", action="store_true")
    scan_parser.add_argument("--fail-on", choices=["none", "gap"], default="none")

    propose_parser = subparsers.add_parser("propose")
    propose_parser.add_argument("--repo", default=".")
    propose_parser.add_argument("--demand", required=True)
    propose_parser.add_argument("--capability", default=None)
    propose_parser.add_argument("--out", default=None)

    register_parser = subparsers.add_parser("register")
    register_parser.add_argument("--repo", default=".")
    register_parser.add_argument("--proposal", required=True)
    register_parser.add_argument("--approved-by", default="")
    register_parser.add_argument("--apply", action="store_true")

    args = parser.parse_args(argv)

    try:
        if args.command == "validate":
            data = _load_registry(args.repo)
            errors = _validate(data)
            if errors:
                for error in errors:
                    print(f"capability lint: {error}", file=sys.stderr)
                return 1
            print("OK: capability registry is valid")
            return 0
        if args.command == "generate":
            return generate(args.repo)
        if args.command == "scan":
            results, inventory_error = scan(args.repo, live=args.live and not args.offline)
            if args.format == "json":
                print(json.dumps({"results": results, "inventory_error": inventory_error}, indent=2))
            else:
                print(_markdown_scan(results, inventory_error))
            if args.fail_on == "gap" and any(item.get("status") == "gap" for item in results):
                return 1
            return 0
        if args.command == "propose":
            proposal = propose(args.repo, args.demand, args.capability)
            output = json.dumps(proposal, indent=2)
            if args.out:
                out_path = _inside_repo(args.repo, args.out, "--out")
                out_path.parent.mkdir(parents=True, exist_ok=True)
                out_path.write_text(output + "\n", encoding="utf-8")
                print(f"wrote {out_path}")
            else:
                print(output)
            return 0 if proposal.get("status") in {"proposed", "unmapped"} else 1
        if args.command == "register":
            return register(args.repo, args.proposal, args.apply, args.approved_by)
    except (ValueError, OSError) as exc:
        print(f"capability lint: {exc}", file=sys.stderr)
        return 2
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
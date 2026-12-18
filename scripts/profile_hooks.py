#!/usr/bin/env python3
"""Copy the default shell hooks into Hermes profiles with per-profile allowlists."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_PROFILES = ["architect", "cos", "factory-owner", "platform", "reviewer", "swe"]
DEFAULT_SOURCE = "default"
PROFILE_RE = re.compile(r"^[a-z][a-z0-9-]{0,63}$")
PROFILE_COMMANDS = {name: ["hermes", "-p", name] for name in ["default", *DEFAULT_PROFILES]}


def validate_profile(name: str) -> None:
    if not PROFILE_RE.fullmatch(name):
        raise ValueError(f"unsafe profile name: {name!r}")


def profile_command(name: str) -> list[str]:
    validate_profile(name)
    try:
        return PROFILE_COMMANDS[name]
    except KeyError as exc:
        raise ValueError(f"unknown profile: {name!r}") from exc


def run(cmd: list[str], *, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, check=check, capture_output=True, text=True)


def hermes_home(profile: str) -> Path:
    if profile == "default":
        return Path.home() / ".hermes"
    return Path.home() / ".hermes" / "profiles" / profile


def config_path(profile: str) -> Path:
    return hermes_home(profile) / "config.yaml"


def allowlist_path(profile: str) -> Path:
    return hermes_home(profile) / "shell-hooks-allowlist.json"


def read_hooks(source: str) -> str:
    result = run(profile_command(source) + ["config", "get", "hooks"], check=False)
    if result.returncode != 0:
        raise RuntimeError(f"could not read hooks from {source}: {result.stderr.strip()}")
    return result.stdout


def backup(profile: str, root: Path) -> dict[str, Path]:
    home = hermes_home(profile)
    target = root / profile
    target.mkdir(parents=True, exist_ok=True)
    copied: dict[str, Path] = {}
    for source in (config_path(profile), allowlist_path(profile)):
        if source.exists():
            destination = target / source.name
            shutil.copy2(source, destination)
            copied[source.name] = destination
    return copied


def merge_allowlist_entries(source_data: dict, target_data: dict) -> int:
    source_approvals = source_data.get("approvals", [])
    target_approvals = target_data.setdefault("approvals", [])
    existing = {
        (entry.get("event"), entry.get("command"))
        for entry in target_approvals
        if isinstance(entry, dict)
    }
    added = 0
    for entry in source_approvals:
        if not isinstance(entry, dict):
            continue
        pair = (entry.get("event"), entry.get("command"))
        if pair in existing:
            continue
        target_approvals.append(entry)
        existing.add(pair)
        added += 1
    return added


def merge_allowlist(profile: str, root: Path) -> int:
    source_allowlist = Path.home() / ".hermes" / "shell-hooks-allowlist.json"
    target = allowlist_path(profile)
    if not source_allowlist.exists():
        return 0
    source_data = json.loads(source_allowlist.read_text(encoding="utf-8"))
    target_data = json.loads(target.read_text(encoding="utf-8")) if target.exists() else {"approvals": []}
    added = merge_allowlist_entries(source_data, target_data)
    if added:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(target_data, indent=2) + "\n", encoding="utf-8")
    return added


def apply_hooks(profile: str, hooks_yaml: str) -> None:
    result = run(
        profile_command(profile) + ["config", "set", "--force", "hooks", hooks_yaml],
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"could not set hooks on {profile}: {result.stderr.strip()}")


def verify(profile: str) -> list[str]:
    result = run(profile_command(profile) + ["hooks", "doctor"], check=False)
    output = result.stdout + result.stderr
    problems = []
    if "not allowlisted" in output:
        problems.append("not allowlisted")
    if "issue(s) found" in output:
        problems.append("doctor issues")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default=DEFAULT_SOURCE, help="profile whose hooks are copied")
    parser.add_argument("--profiles", nargs="+", default=DEFAULT_PROFILES)
    parser.add_argument("--only", help="apply/verify only one profile")
    parser.add_argument("--apply", action="store_true", help="write profile configs and allowlists")
    parser.add_argument("--rollback", action="store_true", help="restore the latest backups")
    args = parser.parse_args()

    profiles = [args.only] if args.only else args.profiles
    try:
        validate_profile(args.source)
        for profile in profiles:
            validate_profile(profile)
    except ValueError as exc:
        print(f"ERROR: {exc}")
        return 2
    hooks_yaml = read_hooks(args.source)

    if args.rollback:
        backups = sorted(Path.home().joinpath(".hermes", "backups", "profile-hooks").iterdir(), reverse=True)
        if not backups:
            print("No profile-hook backups found.")
            return 1
        latest = backups[0]
        for profile in profiles:
            for name, source in (latest / profile).iterdir() if (latest / profile).exists() else []:
                destination = hermes_home(profile) / name
                shutil.copy2(source, destination)
                print(f"restored {profile}/{name}")
        return 0

    if not args.apply:
        print(f"DRY RUN: copy hooks from {args.source} to: {', '.join(profiles)}")
        for profile in profiles:
            print(f"  hermes -p {profile} config set --force hooks <default hooks YAML>")
            print(f"  merge allowlist into {allowlist_path(profile)}")
            print(f"  verify: hermes -p {profile} hooks doctor")
        return 0

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    root = Path.home() / ".hermes" / "backups" / "profile-hooks" / stamp
    root.mkdir(parents=True, exist_ok=True)
    for profile in profiles:
        backup(profile, root)
        apply_hooks(profile, hooks_yaml)
        added = merge_allowlist(profile, root)
        problems = verify(profile)
        if problems:
            print(f"FAIL {profile}: {', '.join(problems)}")
            return 1
        print(f"OK {profile}: hooks installed, allowlist entries added={added}, doctor clean")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
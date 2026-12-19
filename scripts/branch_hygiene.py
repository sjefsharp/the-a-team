#!/usr/bin/env python3
"""Guardrail for merged PR head branches and stale local task branches.

Read-only by default. `remote` checks merged PR head branches; `local` checks
local branches against open PRs and main. This tool never deletes refs. Run it
from the repository root.

Use `remote --all` for a local audit, or `remote --recent-hours 24` in the
post-merge workflow. `local` is the clean-start/finish check.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

TRUNK = "main"
TRUNK_ALIASES = {"main", "master"}
PROTECTED_PREFIXES = ("release/", "hotfix/", "support/")
DEFAULT_LIMIT = 1000


def _run(
    cmd: list[str],
    check: bool = True,
    cwd: Path | None = None,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        check=check,
        text=True,
        capture_output=True,
        cwd=str(cwd) if cwd is not None else None,
    )


def _git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return _run(["git", *args], check=check, cwd=repo)


def _gh_json(args: list[str]) -> list[dict[str, Any]]:
    result = _run(["gh", *args], check=False)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "gh command failed")
    return json.loads(result.stdout or "[]")


def _remote_branch(repo: Path, branch: str) -> tuple[bool, str | None]:
    result = _git(repo, "ls-remote", "--heads", "origin")
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "git ls-remote failed")
    target = f"refs/heads/{branch}"
    for line in result.stdout.splitlines():
        oid, ref = line.split("\t", 1)
        if ref == target:
            return True, oid
    return False, None


def _open_prs(repo: Path) -> list[dict[str, Any]]:
    return _gh_json(
        [
            "pr",
            "list",
            "--limit",
            str(DEFAULT_LIMIT),
            "--state",
            "open",
            "--json",
            "number,headRefName,baseRefName",
        ]
    )


def _merged_prs(repo: Path, limit: int) -> list[dict[str, Any]]:
    return _gh_json(
        [
            "pr",
            "list",
            "--limit",
            str(limit),
            "--state",
            "merged",
            "--json",
            "number,state,headRefName,headRefOid,mergedAt,isCrossRepository,headRepositoryOwner",
        ]
    )


def _parse_time(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def _is_recent(value: str | None, hours: int) -> bool:
    parsed = _parse_time(value)
    if parsed is None:
        return False
    return datetime.now(timezone.utc) - parsed <= timedelta(hours=hours)


def _classify_remote(
    pr: dict[str, Any],
    branch_exists: bool,
    branch_oid: str | None,
    child_open: bool,
) -> tuple[str, str]:
    if pr.get("state") != "MERGED":
        return "skip", "not merged"
    owner = (pr.get("headRepositoryOwner") or {}).get("login")
    if pr.get("isCrossRepository") or owner not in (None, "sjefsharp"):
        return "skip", "fork head; not audited on origin"
    if not branch_exists:
        return "ok", "head branch already absent"
    if child_open:
        return "warn", "open child PR; defer deletion"
    if pr.get("headRefOid") and branch_oid != pr["headRefOid"]:
        return "error", "head branch advanced after merge; inspect before deletion"
    branch = str(pr.get("headRefName") or "")
    if branch in TRUNK_ALIASES or branch.startswith(PROTECTED_PREFIXES):
        return "warn", "protected/long-lived branch; manual cleanup"
    return "error", "merged PR head branch still exists"


def check_remote(
    repo: Path,
    *,
    all_prs: bool,
    recent_hours: int,
    limit: int,
) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    results: list[dict[str, Any]] = []

    prs = _merged_prs(repo, limit=limit)
    if not all_prs and recent_hours > 0:
        prs = [pr for pr in prs if _is_recent(pr.get("mergedAt"), recent_hours)]

    open_prs = _open_prs(repo)
    for pr in prs:
        branch = pr.get("headRefName")
        if not branch:
            continue
        exists, oid = _remote_branch(repo, str(branch))
        child_open = any(
            str(candidate.get("baseRefName")) == str(branch) for candidate in open_prs
        )
        status, reason = _classify_remote(pr, exists, oid, child_open)
        results.append(
            {
                "number": pr.get("number"),
                "branch": branch,
                "status": status,
                "reason": reason,
            }
        )
        if status == "error":
            errors.append(f"PR #{pr.get('number')} ({branch}): {reason}")
        elif status == "warn":
            warnings.append(f"PR #{pr.get('number')} ({branch}): {reason}")

    return {
        "ok": not errors,
        "scope": "remote",
        "errors": errors,
        "warnings": warnings,
        "results": results,
    }


def _local_branches(repo: Path) -> list[str]:
    output = _git(repo, "branch", "--format=%(refname:short)").stdout
    return [line.strip() for line in output.splitlines() if line.strip()]


def _current_branch(repo: Path) -> str:
    return _git(repo, "branch", "--show-current").stdout.strip()


def _is_merged(repo: Path, branch: str) -> bool:
    result = _git(repo, "merge-base", "--is-ancestor", branch, TRUNK, check=False)
    return result.returncode == 0


def check_local(repo: Path) -> dict[str, Any]:
    current = _current_branch(repo)
    branches = _local_branches(repo)
    open_heads = {str(pr.get("headRefName")) for pr in _open_prs(repo)}
    errors: list[str] = []
    warnings: list[str] = []
    results: list[dict[str, Any]] = []

    for branch in branches:
        if branch in TRUNK_ALIASES:
            continue
        if branch == current:
            status, reason = "error", "current branch is not main"
        elif branch in open_heads:
            status, reason = "skip", "open PR; active branch"
        elif _is_merged(repo, branch):
            status, reason = "error", "stale merged local branch; delete after verification"
        else:
            status, reason = (
                "error",
                "unmerged local branch without open PR; park/handoff or reopen PR",
            )
        results.append({"branch": branch, "status": status, "reason": reason})
        if status == "error":
            errors.append(f"{branch}: {reason}")

    return {
        "ok": not errors,
        "scope": "local",
        "current_branch": current,
        "errors": errors,
        "warnings": warnings,
        "results": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    remote = sub.add_parser("remote", help="check merged PR head branches")
    remote.add_argument("--all", action="store_true", help="check all merged PRs")
    remote.add_argument(
        "--recent-hours",
        type=int,
        default=24,
        help="only check merged PRs in the last N hours (default: 24)",
    )

    local = sub.add_parser("local", help="check local task branches")

    args = parser.parse_args()
    repo = Path.cwd().resolve()

    if args.command == "remote":
        result = check_remote(
            repo,
            all_prs=args.all,
            recent_hours=args.recent_hours,
            limit=DEFAULT_LIMIT,
        )
    else:
        result = check_local(repo)

    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
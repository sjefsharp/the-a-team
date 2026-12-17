#!/usr/bin/env python3
"""Guardrails for the factory trunk-based workflow.

This tool is read-only by default. `start --apply` creates one worktree. It does
not delete branches, remote refs, or worktrees automatically.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any


BRANCH_RE = re.compile(
    r"^(feat|fix|chore|docs|refactor|test|ci|perf)/[a-z0-9][a-z0-9.-]*$"
)
TRUNK = "main"


def _git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=check,
        text=True,
        capture_output=True,
    )


def _status(repo: Path) -> str:
    return _git(repo, "status", "--porcelain").stdout


def _current_branch(repo: Path) -> str:
    return _git(repo, "branch", "--show-current").stdout.strip()


def _branches(repo: Path) -> list[str]:
    return [
        line.strip()
        for line in _git(repo, "branch", "--format=%(refname:short)").stdout.splitlines()
        if line.strip()
    ]


def _worktrees(repo: Path) -> list[str]:
    paths: list[str] = []
    for line in _git(repo, "worktree", "list", "--porcelain").stdout.splitlines():
        if line.startswith("worktree "):
            paths.append(line.removeprefix("worktree ").strip())
    return paths


def _result(
    mode: str,
    repo: Path,
    errors: list[str],
    warnings: list[str],
    *,
    current: str | None = None,
    branches: list[str] | None = None,
    worktrees: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "ok": not errors,
        "mode": mode,
        "repo": str(repo),
        "current_branch": current,
        "branches": branches or [],
        "worktrees": worktrees or [],
        "errors": errors,
        "warnings": warnings,
    }


def check_local(repo: Path) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    current = _current_branch(repo)
    branches = _branches(repo)
    worktrees = _worktrees(repo)

    dirty = _status(repo).strip()
    if dirty:
        errors.append("primary worktree is dirty; commit or set work aside before starting")
    if current != TRUNK:
        errors.append(f"primary must be on {TRUNK}; current branch is {current or 'detached'}")

    for branch in branches:
        if branch == TRUNK:
            continue
        if not BRANCH_RE.match(branch):
            errors.append(f"non-standard local branch: {branch}")

    root = repo.parent / f"{repo.name}.worktrees"
    for path in worktrees:
        resolved = Path(path).resolve()
        if resolved == repo.resolve():
            continue
        try:
            resolved.relative_to(root.resolve())
        except ValueError:
            warnings.append(f"worktree outside {root}: {path}")

    return _result(
        "local",
        repo,
        errors,
        warnings,
        current=current,
        branches=branches,
        worktrees=worktrees,
    )


def check_pr(repo: Path, head_branch: str | None = None) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    current = _current_branch(repo)
    dirty = _status(repo).strip()
    detached = False

    if not current:
        current = head_branch or os.environ.get("GITHUB_HEAD_REF", "")
        detached = bool(current)
    if dirty:
        errors.append("PR checkout is dirty")
    if not current:
        errors.append("PR checkout is detached")
    elif detached:
        warnings.append("detached PR checkout; using the pull request head branch")
    elif not BRANCH_RE.match(current):
        errors.append(f"non-standard PR branch: {current}")

    return _result(
        "pr",
        repo,
        errors,
        warnings,
        current=current,
        branches=_branches(repo),
        worktrees=_worktrees(repo),
    )


def start(repo: Path, branch: str, apply: bool) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    if not BRANCH_RE.match(branch):
        errors.append(f"non-standard branch: {branch}")
    if _status(repo).strip():
        errors.append("primary worktree is dirty")
    if _current_branch(repo) != TRUNK:
        errors.append(f"primary must be on {TRUNK} before starting")

    path = repo.parent / f"{repo.name}.worktrees" / branch
    if path.exists():
        errors.append(f"worktree already exists: {path}")
    if errors:
        return _result(
            "start",
            repo,
            errors,
            warnings,
            current=_current_branch(repo),
            branches=_branches(repo),
            worktrees=_worktrees(repo),
        )

    plan = {
        "ok": True,
        "mode": "start",
        "repo": str(repo),
        "branch": branch,
        "path": str(path),
        "applied": False,
        "command": f"git worktree add {path} {branch}",
    }
    if apply:
        path.parent.mkdir(parents=True, exist_ok=True)
        _git(repo, "worktree", "add", str(path), branch)
        _git(path, "config", "core.hooksPath", ".githooks")
        plan["applied"] = True
    return plan


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    check = sub.add_parser("check", help="check the primary worktree")
    check.add_argument("--repo", default=".")

    check_pr_parser = sub.add_parser("check-pr", help="check a PR checkout")
    check_pr_parser.add_argument("--repo", default=".")

    start_parser = sub.add_parser("start", help="plan or create a task worktree")
    start_parser.add_argument("--repo", default=".")
    start_parser.add_argument("--branch", required=True)
    start_parser.add_argument("--apply", action="store_true")

    args = parser.parse_args()
    repo = Path(args.repo).resolve()

    if args.command == "check":
        result = check_local(repo)
    elif args.command == "check-pr":
        result = check_pr(repo)
    else:
        result = start(repo, args.branch, args.apply)

    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
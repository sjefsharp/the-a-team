#!/usr/bin/env python3
"""Check or remove linked worktrees, keeping the primary worktree."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    )


def _worktrees(repo: Path) -> list[Path]:
    output = _git(repo, "worktree", "list", "--porcelain").stdout
    paths: list[Path] = []
    for line in output.splitlines():
        if line.startswith("worktree "):
            paths.append(Path(line.removeprefix("worktree ")))
    return paths


def _result(repo: Path, extra: list[Path], applied: bool) -> dict[str, object]:
    return {
        "ok": not extra,
        "repo": str(repo),
        "primary": str(repo.resolve()),
        "extra_worktrees": [str(path) for path in extra],
        "applied": applied,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".")
    parser.add_argument(
        "--apply",
        action="store_true",
        help="remove linked worktrees under the repo's worktree root",
    )
    args = parser.parse_args()
    repo = Path(args.repo).resolve()
    try:
        paths = _worktrees(repo)
    except subprocess.CalledProcessError:
        print(json.dumps({"ok": False, "error": "not a git worktree"}))
        return 2
    primary = repo.resolve()
    extra = [path for path in paths if path.resolve() != primary]
    root = repo.parent / f"{repo.name}.worktrees"
    removable: list[Path] = []
    blocked: list[Path] = []
    for path in extra:
        try:
            path.resolve().relative_to(root.resolve())
            removable.append(path)
        except ValueError:
            blocked.append(path)
    if args.apply:
        if blocked:
            print(json.dumps(_result(repo, blocked, True)))
            return 1
        for path in removable:
            _git(repo, "worktree", "remove", "--force", str(path))
        _git(repo, "worktree", "prune")
    print(json.dumps(_result(repo, blocked if not args.apply else removable, args.apply)))
    return 0 if not blocked else 1


if __name__ == "__main__":
    raise SystemExit(main())
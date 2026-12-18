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


def _result(
    repo: Path,
    primary: Path,
    extra: list[Path],
    applied: bool,
    blocked: list[Path] | None = None,
    removed: list[Path] | None = None,
) -> dict[str, object]:
    blocked = blocked or []
    removed = removed or []
    return {
        "ok": not blocked and not extra,
        "repo": str(repo),
        "primary": str(primary),
        "extra_worktrees": [str(path) for path in extra],
        "blocked_worktrees": [str(path) for path in blocked],
        "removed_worktrees": [str(path) for path in removed],
        "applied": applied,
    }


def _dirty(path: Path) -> bool:
    return bool(_git(path, "status", "--porcelain").stdout.strip())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".")
    parser.add_argument(
        "--apply",
        action="store_true",
        help="remove clean linked worktrees under the repo worktree root",
    )
    args = parser.parse_args()
    repo = Path(args.repo).resolve()
    try:
        paths = _worktrees(repo)
    except subprocess.CalledProcessError:
        print(json.dumps({"ok": False, "error": "not a git worktree"}))
        return 2
    if not paths:
        print(json.dumps({"ok": False, "error": "no worktrees"}))
        return 2
    primary = paths[0].resolve()
    extra = [path.resolve() for path in paths[1:]]
    root = primary.parent / f"{primary.name}.worktrees"
    blocked: list[Path] = []
    removable: list[Path] = []
    for path in extra:
        try:
            path.relative_to(root.resolve())
        except ValueError:
            blocked.append(path)
            continue
        if _dirty(path):
            blocked.append(path)
            continue
        removable.append(path)
    if args.apply:
        removed: list[Path] = []
        for path in removable:
            _git(repo, "worktree", "remove", str(path))
            removed.append(path)
        _git(repo, "worktree", "prune")
        remaining = [path for path in extra if path not in removed]
        print(json.dumps(_result(repo, primary, remaining, True, blocked, removed)))
        return 0 if not blocked and not remaining else 1
    print(json.dumps(_result(repo, primary, extra, False, blocked, [])))
    return 0 if not blocked and not extra else 1


if __name__ == "__main__":
    raise SystemExit(main())
#!/usr/bin/env python3
"""Print the AGENTS.md hierarchy that applies to a cwd inside a repo."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path


def _applicable_agents(repo: Path, cwd: Path) -> list[Path]:
    try:
        relative = cwd.relative_to(repo)
    except ValueError:
        return [repo / "AGENTS.md"] if (repo / "AGENTS.md").exists() else []
    directories = [repo]
    current = repo
    for part in relative.parts:
        current = current / part
        directories.append(current)
    return [directory / "AGENTS.md" for directory in directories if (directory / "AGENTS.md").is_file()]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="repository root")
    parser.add_argument("--cwd", default=None, help="working directory whose hierarchy to print")
    args = parser.parse_args()
    repo = Path(args.repo).resolve()
    cwd = Path(args.cwd or os.getcwd()).resolve()
    if not repo.is_dir():
        print(json_error(f"repo not found: {repo}"))
        return 2
    if not cwd.is_dir():
        print(json_error(f"cwd not found: {cwd}"))
        return 2
    try:
        cwd.relative_to(repo)
    except ValueError:
        print(json_error(f"cwd is outside repo: {cwd}"))
        return 2
    files = _applicable_agents(repo, cwd)
    if not files:
        print("No AGENTS.md applies to this cwd.")
        return 0
    for index, path in enumerate(files):
        print(f"## AGENTS.md: {path}")
        print(path.read_text(encoding="utf-8").rstrip())
        if index < len(files) - 1:
            print()
    return 0


def json_error(message: str) -> str:
    import json

    return json.dumps({"ok": False, "error": message})


if __name__ == "__main__":
    raise SystemExit(main())
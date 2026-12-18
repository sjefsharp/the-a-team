#!/usr/bin/env python3
"""Run the applicable code-comments pilot checks on changed files.

The pilot enforces Python comments. Other languages are deliberately not run
until their parsers and policies are tested. Generated/vendored paths are
skipped so the gate does not churn third-party code.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

SKIP_COMPONENTS = {
    ".git",
    "node_modules",
    "vendor",
    "third_party",
    "dist",
    "build",
    ".venv",
    "venv",
}


SKIP_SUFFIXES = (
    ".min.js",
    ".min.css",
    ".lock",
    ".pyc",
    ".so",
    ".dylib",
)


def _git(args: list[str]) -> str:
    result = subprocess.run(  # nosec AaKKQAoRh1JzQELMv3qo
        ["git", *args],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"git {' '.join(args)} failed")
    return result.stdout


def _changed_paths(base: str, staged: bool) -> list[str]:
    if staged:
        output = _git(["diff", "--cached", "--name-only", "--diff-filter=ACMR"])
    else:
        output = _git(["diff", "--name-only", "--diff-filter=ACMR", f"{base}...HEAD"])
    return [line.strip() for line in output.splitlines() if line.strip()]


def _statuses(base: str, staged: bool) -> dict[str, str]:
    if staged:
        output = _git(["diff", "--cached", "--name-status"])
    else:
        output = _git(["diff", "--name-status", f"{base}...HEAD"])
    statuses: dict[str, str] = {}
    for line in output.splitlines():
        parts = line.split("\t")
        if len(parts) >= 2:
            statuses[parts[-1]] = parts[0]
    return statuses


def _applicable(path: str) -> bool:
    if path.endswith(SKIP_SUFFIXES):
        return False
    return path.endswith(".py") and not any(part in SKIP_COMPONENTS for part in Path(path).parts)


def _run(command: list[str]) -> int:
    result = subprocess.run(command, check=False, text=True, capture_output=True)  # nosec AaKKQAoRh1JzQELMv3qn
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)
    return result.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="origin/main", help="comparison base")
    parser.add_argument("--staged", action="store_true", help="check staged changes")
    parser.add_argument("--warn", action="store_true", help="report but exit 0")
    parser.add_argument("--paths", nargs="*", default=None, help="explicit paths")
    args = parser.parse_args()

    paths = args.paths or _changed_paths(args.base, args.staged)
    python_paths = [path for path in paths if _applicable(path)]
    if not python_paths:
        return 0

    if args.warn:
        strict_paths = []
        warn_paths = python_paths
    elif args.paths:
        strict_paths = python_paths
        warn_paths = []
    else:
        statuses = _statuses(args.base, args.staged)
        strict_paths = [path for path in python_paths if statuses.get(path, "").startswith("A")]
        warn_paths = [path for path in python_paths if path not in set(strict_paths)]

    status = 0
    if strict_paths:
        status = max(
            status,
            _run([sys.executable, "scripts/comment_policy.py", *strict_paths]),
        )
    if warn_paths:
        status = max(
            status,
            _run(
                [sys.executable, "scripts/comment_policy.py", *warn_paths, "--warn"]
            ),
        )
    if shutil.which("ruff"):
        status = max(status, _run(["ruff", "check", *python_paths]))
    return status


if __name__ == "__main__":
    raise SystemExit(main())
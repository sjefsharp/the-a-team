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
import tempfile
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

COMMENT_POLICY = Path(__file__).resolve().parent / "comment_policy.py"


def _git(args: list[str]) -> str:
    result = subprocess.run(  # NOSONAR
        ["git", *args],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"git {' '.join(args)} failed")
    return result.stdout


def _split_z(output: str) -> list[str]:
    return [part for part in output.split("\0") if part]


def _changed_paths(base: str, staged: bool) -> list[str]:
    if staged:
        output = _git(["diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z"])
    else:
        output = _git(["diff", "--name-only", "--diff-filter=ACMR", f"{base}...HEAD", "-z"])
    return _split_z(output)


def _statuses(base: str, staged: bool) -> dict[str, str]:
    if staged:
        output = _git(["diff", "--cached", "--name-status", "-z"])
    else:
        output = _git(["diff", "--name-status", f"{base}...HEAD", "-z"])
    return _parse_name_status(output)


def _staged_statuses() -> dict[str, str]:
    return _parse_name_status(_git(["diff", "--cached", "--name-status", "-z"]))


def _parse_name_status(output: str) -> dict[str, str]:
    parts = _split_z(output)
    statuses: dict[str, str] = {}
    index = 0
    while index < len(parts):
        status = parts[index]
        index += 1
        if status.startswith(("R", "C")):
            if index + 1 >= len(parts):
                break
            old_path = parts[index]
            new_path = parts[index + 1]
            index += 2
            statuses[new_path] = status
        elif index < len(parts):
            statuses[parts[index]] = status
            index += 1
    return statuses


def _staged_contents(paths: list[str], root: Path) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for path in paths:
        content = _git(["show", f":{path}"])
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        mapping[path] = str(target)
    return mapping


def _applicable(path: str) -> bool:
    if path.endswith(SKIP_SUFFIXES):
        return False
    return path.endswith(".py") and not any(part in SKIP_COMPONENTS for part in Path(path).parts)


def _run(command: list[str]) -> int:
    result = subprocess.run(command, check=False, text=True, capture_output=True)  # NOSONAR
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)
    return result.returncode


def _evaluate(
    paths: list[str],
    statuses: dict[str, str],
    explicit: bool,
    warn: bool,
) -> int:
    if not paths:
        return 0
    if warn:
        strict_paths: list[str] = []
        warn_paths = paths
    elif explicit:
        strict_paths = paths
        warn_paths = []
    else:
        strict_paths = [path for path in paths if statuses.get(path, "").startswith("A")]
        warn_paths = [path for path in paths if path not in set(strict_paths)]

    status = 0
    if strict_paths:
        status = max(
            status,
            _run([sys.executable, str(COMMENT_POLICY), *strict_paths]),
        )
    if warn_paths:
        status = max(
            status,
            _run(
                [
                    sys.executable,
                    str(COMMENT_POLICY),
                    *warn_paths,
                    "--warn",
                ]
            ),
        )
    if shutil.which("ruff"):
        ruff_status = _run(["ruff", "check", *paths])
        if not warn:
            status = max(status, ruff_status)
    return status


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="origin/main", help="comparison base")
    parser.add_argument("--staged", action="store_true", help="check staged changes")
    parser.add_argument("--warn", action="store_true", help="report but exit 0")
    parser.add_argument("--paths", nargs="*", default=None, help="explicit paths")
    args = parser.parse_args()

    if args.paths:
        paths = args.paths
        statuses = {path: "A" for path in paths}
        python_paths = [path for path in paths if _applicable(path)]
        return _evaluate(python_paths, statuses, True, args.warn)

    if args.staged:
        with tempfile.TemporaryDirectory() as tmp:
            staged = _staged_statuses()
            python_paths = [path for path in staged if _applicable(path)]
            staged_map = _staged_contents(python_paths, Path(tmp))
            mapped = {staged_map[path]: status for path, status in staged.items() if path in staged_map}
            return _evaluate(
                [staged_map[path] for path in python_paths],
                mapped,
                False,
                args.warn,
            )

    paths = _changed_paths(args.base, args.staged)
    statuses = _statuses(args.base, args.staged)
    python_paths = [path for path in paths if _applicable(path)]
    return _evaluate(python_paths, statuses, False, args.warn)


if __name__ == "__main__":
    raise SystemExit(main())
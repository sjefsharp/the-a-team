#!/usr/bin/env python3
"""Build and print the native GitHub PR Artifact publish command.

This is a command builder/validator for `gh pr-artifact publish`. It validates
arguments and prints the exact command; actual publishing is done by
`make publish-pr-artifact` or `gh pr-artifact publish` directly, so this module
never shells out to user-supplied arguments.
"""

from __future__ import annotations

import argparse
import re
import shlex
import sys
from pathlib import Path

PR_URL_RE = re.compile(r"^https://github\.com/[^/]+/[^/]+/pull/\d+$")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="pr_artifact_publish.py",
        description="Build the gh pr-artifact publish command.",
    )
    parser.add_argument("--pr-url", required=True, help="GitHub pull request URL")
    parser.add_argument("--name", required=True, help="Artifact name to create/update")
    parser.add_argument(
        "--body-file",
        required=True,
        help="Markdown/HTML file to publish (use - for stdin)",
    )
    parser.add_argument(
        "--attach",
        action="append",
        default=[],
        help="Attach a file referenced by the report; repeatable",
    )
    parser.add_argument("--commit", default=None, help="Full commit OID to associate")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Accepted for compatibility; this module only prints the command",
    )
    return parser.parse_args(argv)


def build_publish_command(args: argparse.Namespace) -> list[str]:
    if not PR_URL_RE.fullmatch(args.pr_url.strip()):
        raise ValueError(f"invalid PR URL: {args.pr_url}")
    if args.body_file != "-" and not Path(args.body_file).exists():
        raise FileNotFoundError(f"body file not found: {args.body_file}")
    for attach in args.attach:
        if not Path(attach).exists():
            raise FileNotFoundError(f"attachment not found: {attach}")
    command = [
        "gh",
        "pr-artifact",
        "publish",
        args.pr_url,
        "--name",
        args.name,
        "--body-file",
        args.body_file,
    ]
    for attach in args.attach:
        command.extend(["--attach", attach])
    if args.commit:
        command.extend(["--commit", args.commit])
    return command


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    command = build_publish_command(args)
    print(" ".join(shlex.quote(part) for part in command))
    return 0


if __name__ == "__main__":
    sys.exit(main())
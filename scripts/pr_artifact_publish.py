#!/usr/bin/env python3
"""Publish a native GitHub pull-request artifact with the gh-pr-artifact extension.

This is a thin wrapper around `gh pr-artifact publish`. It validates arguments
and emits the exact command it runs; `--dry-run` verifies arguments without
calling GitHub.
"""

from __future__ import annotations

import argparse
import re
import shlex
import subprocess
import sys
from pathlib import Path

PR_URL_RE = re.compile(
    r"^https://github\.com/[^/]+/[^/]+/pull/\d+$"
)
GH_PR_ARTIFACT = "gh-pr-artifact"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="pr_artifact_publish.py",
        description="Publish a native GitHub PR artifact.",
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
        help="Print the command without running gh",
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


def extension_installed() -> bool:
    try:
        result = subprocess.run(
            ["gh", "extension", "list"],
            capture_output=True,
            text=True,
            check=True,
        )
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        raise RuntimeError(f"cannot run `gh extension list`: {exc}") from exc
    return any(GH_PR_ARTIFACT in line for line in result.stdout.splitlines())


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    command = build_publish_command(args)
    quoted = " ".join(shlex.quote(part) for part in command)
    if args.dry_run:
        print(quoted)
        return 0
    if not extension_installed():
        print(
            f"gh extension {GH_PR_ARTIFACT} is not installed. "
            f"Run: gh extension install github/gh-pr-artifact",
            file=sys.stderr,
        )
        return 1
    try:
        subprocess.run(command, check=True)
    except subprocess.CalledProcessError as exc:
        print(f"`gh pr-artifact publish` failed: {exc}", file=sys.stderr)
        return exc.returncode
    except FileNotFoundError as exc:
        print(f"gh CLI not found: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
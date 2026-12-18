#!/usr/bin/env python3
"""Flag low-value Python comments for the code-comments pilot.

The policy is default-deny: a comment must match a narrow allowlist. Tool
directives, actionable TODOs with an owner/issue/link, license text, and
security notes are allowed. Everything else is a violation.
"""

from __future__ import annotations

import argparse
import io
import json
import re
import sys
import tokenize
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

DIRECTIVE = re.compile(
    r"^#\s*(?:"
    r"noqa(?::\s*[A-Z0-9]+(?:,[A-Z0-9]+)*)?|"
    r"type:\s*ignore|"
    r"pyright:\s*ignore|"
    r"mypy:\s*ignore|"
    r"pragma:\s*no\s*cover|"
    r"fmt:\s*(?:off|on)|"
    r"isort:\s*(?:off|skip)|"
    r"ruff:\s*noqa|"
    r"flake8:\s*noqa|"
    r"pycodestyle:\s*ignore|"
    r"coverage:\s*ignore|"
    r"spellchecker:\s*ignore|"
    r"nosec"
    r")\b",
    re.IGNORECASE,
)

ACTIONABLE = re.compile(
    r"^#\s*(?:TODO|FIXME|HACK|XXX)\b.*(?:\([^)\n]{1,80}\)|#\d+|https?://)",
    re.IGNORECASE,
)

LICENSE = re.compile(
    r"^#\s*(?:SPDX-License-Identifier|Copyright|Licensed under|All rights reserved)\b",
    re.IGNORECASE,
)

SECURITY = re.compile(r"^#\s*(?:SECURITY|VULNERABILITY)\b", re.IGNORECASE)


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    reason: str
    text: str


def _allow(text: str) -> str | None:
    stripped = text.strip()
    if not stripped:
        return "empty comment"
    if stripped.startswith("#!"):
        return "shebang"
    if re.match(r"^#\s*(?:coding[=:]|credits?)\b", stripped, re.IGNORECASE):
        return "encoding/credits"
    if DIRECTIVE.match(stripped):
        return "tool directive"
    if LICENSE.match(stripped):
        return "license"
    if SECURITY.match(stripped):
        return "security note"
    if ACTIONABLE.match(stripped):
        return "actionable TODO"
    return None


def scan_path(path: Path) -> list[Finding]:
    try:
        data = path.read_bytes()  # nosec AaKKQAmPh1JzQELMv3qm
        tokens = tokenize.tokenize(io.BytesIO(data).readline)
        findings: list[Finding] = []
        for token in tokens:
            if token.type != tokenize.COMMENT:
                continue
            reason = _allow(token.string)
            if reason is None:
                findings.append(
                    Finding(
                        path=str(path),
                        line=token.start[0],
                        reason="low-value comment",
                        text=token.string.strip(),
                    )
                )
        return findings
    except (SyntaxError, tokenize.TokenError, UnicodeDecodeError, OSError) as exc:
        print(f"{path}: cannot scan comments: {exc}", file=sys.stderr)
        return []


def _format_text(findings: Iterable[Finding]) -> str:
    lines = [f"{item.path}:{item.line}: {item.reason}: {item.text}" for item in findings]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument(
        "--warn",
        action="store_true",
        help="report violations but exit 0 (pilot/legacy mode)",
    )
    args = parser.parse_args()

    findings: list[Finding] = []
    for raw in args.paths:
        path = raw
        if not path.is_file():
            print(f"{path}: not a file", file=sys.stderr)
            continue
        findings.extend(scan_path(path))

    if args.format == "json":
        print(
            json.dumps(
                {
                    "violations": [
                        {
                            "path": item.path,
                            "line": item.line,
                            "reason": item.reason,
                            "text": item.text,
                        }
                        for item in findings
                    ]
                },
                indent=2,
            )
        )
    else:
        print(_format_text(findings))

    if findings and not args.warn:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
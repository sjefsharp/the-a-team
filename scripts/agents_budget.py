#!/usr/bin/env python3
"""Report the AGENTS.md root budget without editing it."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from agents_md_rules import rule_ids

CAP = 100


def sections(text: str) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    start: int | None = None
    name = ""
    lines = text.splitlines()
    for number, line in enumerate(lines, 1):
        if line.startswith("## ") or line.startswith("### "):
            if start is not None:
                result.append({"name": name, "start": start, "end": number - 1})
            start = number
            name = line.lstrip("#").strip()
    if start is not None:
        result.append({"name": name, "start": start, "end": len(lines)})
    return result


def build(root: Path) -> dict[str, Any]:
    root = root.resolve()
    if root.name != "AGENTS.md" or Path.cwd().resolve() not in root.parents:
        raise ValueError("root must be AGENTS.md under the current directory")
    text = root.read_text(encoding="utf-8")
    lines = len(text.splitlines())
    ids = rule_ids(text)
    headroom = CAP - lines
    return {
        "root": str(root),
        "lines": lines,
        "cap": CAP,
        "headroom": headroom,
        "context_row_lines": 1,
        "can_add_context": headroom >= 1,
        "pressure": headroom < 1,
        "rule_count": len(ids),
        "rule_ids": ids,
        "sections": sections(text),
        "non_rule_lines": sum(1 for line in text.splitlines() if not line.startswith("#")),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="Repository root")
    parser.add_argument("--json", action="store_true", help="Print JSON")
    parser.add_argument("--strict", action="store_true", help="Exit 2 when no context headroom")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    if repo != Path.cwd().resolve():
        raise SystemExit("--repo must be the current directory")
    root = repo / "AGENTS.md"
    if not root.exists():
        raise SystemExit(f"missing AGENTS.md: {root}")
    report = build(root)

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"{report['root']}: {report['lines']}/{report['cap']} lines")
        print(f"rules: {report['rule_count']}")
        print(f"headroom: {report['headroom']}")
        if report["pressure"]:
            print("pressure: no room for a context row; use skills/agents-md-budget")

    return 2 if args.strict and report["pressure"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
#!/usr/bin/env python3
"""Validate a proposed AGENTS.md before applying it."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from agents_md_rules import blocks, label_count

CAP = 100
REQUIRED_LABELS = ("Action", "Verification", "Enforcement")


def frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            data: dict[str, str] = {}
            for line in lines[1:index]:
                if ":" in line:
                    key, value = line.split(":", 1)
                    data[key.strip()] = value.strip()
            return data
    return {}


def _allowed_paths(repo: Path, proposed: Path) -> tuple[Path, Path]:
    repo = repo.resolve()
    proposed = proposed.resolve()
    if proposed == repo or repo in proposed.parents:
        return repo, proposed
    raise ValueError("proposed file must be inside the repository")


def validate(repo: Path, proposed_path: Path) -> dict[str, Any]:
    repo, proposed = _allowed_paths(repo, proposed_path)
    original = (repo / "AGENTS.md").read_text(encoding="utf-8")
    proposed_text = proposed.read_text(encoding="utf-8")
    errors: list[str] = []

    if len(proposed_text.splitlines()) > CAP:
        errors.append(f"proposed root has {len(proposed_text.splitlines())} lines; cap is {CAP}")
    if "## Normative rules" not in proposed_text:
        errors.append("proposed root is missing '## Normative rules'")

    before = blocks(original)
    after = blocks(proposed_text)
    before_ids = set(before)
    after_ids = set(after)
    for rule_id in sorted(before_ids - after_ids):
        errors.append(f"rule lost: {rule_id}")
    for rule_id in sorted(after_ids - before_ids):
        errors.append(f"new rule without original: {rule_id}")

    for rule_id in sorted(before_ids & after_ids):
        for label in REQUIRED_LABELS:
            before_count = label_count(before[rule_id], label)
            after_count = label_count(after[rule_id], label)
            if after_count < before_count:
                errors.append(f"{rule_id}: {label} count dropped from {before_count} to {after_count}")

    metadata = frontmatter(proposed_text)
    for label in ("id", "scope", "owner", "status"):
        if label not in metadata or not metadata[label]:
            errors.append(f"frontmatter missing nonempty {label}")

    return {
        "ok": not errors,
        "proposed": str(proposed),
        "lines": len(proposed_text.splitlines()),
        "cap": CAP,
        "rule_count": len(after_ids),
        "errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="Repository root")
    parser.add_argument("--proposed", required=True, help="Proposed AGENTS.md path")
    parser.add_argument("--json", action="store_true", help="Print JSON")
    args = parser.parse_args()

    try:
        result = validate(Path(args.repo), Path(args.proposed))
    except (OSError, ValueError) as exc:
        result = {
            "ok": False,
            "proposed": args.proposed,
            "lines": 0,
            "cap": CAP,
            "rule_count": 0,
            "errors": [str(exc)],
        }

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"{result['proposed']}: {'OK' if result['ok'] else 'REJECTED'} ({result['lines']} lines)")
        for error in result["errors"]:
            print(f"- {error}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
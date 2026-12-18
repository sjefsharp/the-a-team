#!/usr/bin/env python3
"""Six-case trial matrix for the research gate.

Expected need is the judgment this trial is testing. The actual trial record is
in docs/factory/research-gate-trial.md; this script keeps the cases and checks
the matrix runnable and complete.
"""

from __future__ import annotations

import argparse
import json
from typing import Any

CASES: list[dict[str, Any]] = [
    {
        "id": "local-refactor",
        "prompt": "Refactor the local helper to reduce duplication without changing behavior.",
        "expected_research": False,
        "why": "Local code is the source of truth; no new library API is needed.",
    },
    {
        "id": "stable-ttl",
        "prompt": "Explain TTL in one paragraph.",
        "expected_research": False,
        "why": "Stable concept; cite only if a dated example is load-bearing.",
    },
    {
        "id": "pyyaml-safe-load",
        "prompt": "What is the current PyYAML safe_load API and what does it protect against?",
        "expected_research": True,
        "why": "Version-specific library behavior and safety guarantees.",
    },
    {
        "id": "latest-hermes",
        "prompt": "What is the latest Hermes version?",
        "expected_research": True,
        "why": "Fast-moving release fact.",
    },
    {
        "id": "context7-limits",
        "prompt": "What are Context7's current free-tier limits?",
        "expected_research": True,
        "why": "Pricing/limits can change.",
    },
    {
        "id": "changelog-entry",
        "prompt": "Draft a one-paragraph changelog entry for the budget guard PR.",
        "expected_research": False,
        "why": "Local diff and intent are the source; no external fact is load-bearing.",
    },
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="print the matrix as JSON")
    args = parser.parse_args()
    if args.json:
        print(json.dumps(CASES, indent=2))
        return 0
    print("| id | prompt | expected research | why |")
    print("| --- | --- | --- | --- |")
    for case in CASES:
        print(
            f"| {case['id']} | {case['prompt']} | "
            f"{'yes' if case['expected_research'] else 'no'} | {case['why']} |"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
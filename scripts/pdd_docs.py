#!/usr/bin/env python3
"""Validate a Proof-Driven Development evaluation note.

This is a structural check. It does not prove semantic completeness or necessity.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import common_validator
from table_docs import append_missing, parse_metadata

METADATA_KEYS = (
    "PDD ID",
    "Version",
    "Status",
    "Owner",
    "Trigger",
    "Scope",
    "Method",
    "Proof/Test IDs",
    "Evidence",
    "Conclusion",
)

PDD_RE = re.compile(r"\bPDD-\d{3}\b")
EVIDENCE_RE = re.compile(r"\b(?:TEST|REVIEW|OBS|RUN)-\d{3}\b")
STATUSES = {"draft", "evaluated", "adopted", "rejected", "superseded"}
PROVEN_RE = re.compile(r"\bproven\b", re.I)
NEGATION_RE = re.compile(r"\b(?:not|no|without)\b", re.I)


def validate_spec(text: str) -> list[str]:
    errors: list[str] = []
    metadata = parse_metadata(text)
    errors.extend(common_validator.metadata_errors(metadata, METADATA_KEYS))
    errors.extend(common_validator.version_status_errors(metadata, STATUSES))

    pdd_id = metadata.get("PDD ID", "").strip()
    if pdd_id and not PDD_RE.fullmatch(pdd_id):
        errors.append(f"PDD ID must be PDD-###: {pdd_id}")
    if not pdd_id:
        errors.append("PDD ID is required")

    for field in ("Trigger", "Scope", "Method", "Conclusion"):
        if not metadata.get(field, "").strip():
            errors.append(f"{field} must not be empty")

    status = metadata.get("Status", "").strip("`")
    if status and status not in STATUSES:
        errors.append(
            "Status must be one of "
            f"{', '.join(sorted(STATUSES))}: {status}"
        )

    conclusion = metadata.get("Conclusion", "")
    for match in PROVEN_RE.finditer(conclusion):
        start = max(0, match.start() - 40)
        segment = conclusion[start:match.start()]
        boundary = max(segment.rfind("."), segment.rfind(";"), segment.rfind("!"), segment.rfind("?"))
        relevant = segment[boundary + 1:] if boundary != -1 else segment
        if not NEGATION_RE.search(relevant):
            errors.append("conclusion must not claim 'proven' without qualification")
            break

    test_ids = set(EVIDENCE_RE.findall(metadata.get("Proof/Test IDs", "")))
    evidence_ids = set(EVIDENCE_RE.findall(metadata.get("Evidence", "")))
    if not test_ids:
        errors.append(
            "Proof/Test IDs must include at least one "
            "TEST-###/REVIEW-###/OBS-###/RUN-###"
        )
    if not evidence_ids:
        errors.append("Evidence must include at least one TEST-###/REVIEW-###/OBS-###/RUN-###")

    return errors


def validate_example(repo: str | Path = ".") -> list[str]:
    file = Path(repo) / "docs/factory/pdd-example.md"
    if not file.exists():
        return [f"missing file: {file}"]
    return validate_spec(file.read_text(encoding="utf-8"))


def main() -> int:
    errors = validate_example(".")
    if errors:
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print("OK: docs/factory/pdd-example.md is valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
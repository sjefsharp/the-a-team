#!/usr/bin/env python3
"""Validate a Test-Driven Development test-plan fixture and traceability.

This is a structural check. It does not prove semantic completeness or necessity.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import common_validator
from table_docs import append_missing, parse_metadata

METADATA_KEYS = (
    "Name",
    "Version",
    "Status",
    "Owner",
    "Source/brief",
    "Requirements",
    "Acceptance",
    "Test Tiers",
    "Test IDs",
    "Evidence",
    "TDD Loop",
)

TIER_NAMES = {
    "unit",
    "integration",
    "contract",
    "system",
    "end-to-end",
    "regression",
}
TIER_RE = re.compile(r"unit|integration|contract|system|end-to-end|regression", re.I)
TEST_ID_RE = re.compile(r"\bTEST-\d{3}\b")
REQ_RE = re.compile(r"\b(?:FR|NFR)-\d{3}\b")
AC_RE = re.compile(r"\bAC-\d{3}\b")
EVIDENCE_RE = re.compile(r"\b(?:TEST|REVIEW|OBS|RUN)-\d{3}\b")
TEST_STATUSES = {"pass", "fail", "not-applicable"}

TDD_HEADER = [
    "Tier",
    "Purpose",
    "Example",
    "Requirement IDs",
    "Acceptance IDs",
    "Test IDs",
    "Evidence IDs",
    "Status",
    "Reason",
]

ID_PATTERNS = {
    "test IDs": (TEST_ID_RE, "Test IDs"),
    "evidence": (EVIDENCE_RE, "Evidence"),
    "requirements": (REQ_RE, "Requirements"),
    "acceptance": (AC_RE, "Acceptance"),
}
ID_MESSAGES = {
    "test IDs": "Test IDs must include at least one TEST-###",
    "evidence": "Evidence must include at least one TEST-###/REVIEW-###/OBS-###/RUN-###",
    "requirements": "Requirements must include at least one FR-### or NFR-###",
    "acceptance": "Acceptance must include at least one AC-###",
}


def validate_spec(text: str) -> list[str]:
    errors: list[str] = []
    metadata = parse_metadata(text)
    errors.extend(common_validator.metadata_errors(metadata, METADATA_KEYS))
    errors.extend(common_validator.version_status_errors(metadata))

    declared_tiers = {
        tier.strip().lower()
        for tier in metadata.get("Test Tiers", "").split(",")
        if tier.strip()
    }
    if not declared_tiers:
        errors.append("Test Tiers must include at least one tier")
    invalid_tiers = sorted(declared_tiers - TIER_NAMES)
    if invalid_tiers:
        errors.append("invalid test tier(s): " + ", ".join(invalid_tiers))

    declared = common_validator.declared_ids(metadata, ID_PATTERNS)
    errors.extend(common_validator.at_least_one_errors(declared, ID_MESSAGES))

    declared_by_column = {
        "Test IDs": declared["test IDs"],
        "Evidence IDs": declared["evidence"],
        "Requirement IDs": declared["requirements"],
        "Acceptance IDs": declared["acceptance"],
    }

    tier_errors, seen_tiers, mapped = common_validator.table_rows_errors(
        text,
        TDD_HEADER,
        {
            "Requirement IDs": REQ_RE,
            "Acceptance IDs": AC_RE,
            "Test IDs": TEST_ID_RE,
            "Evidence IDs": EVIDENCE_RE,
        },
        declared_by_column,
        row_label="tier",
        primary_column="Tier",
        primary_pattern=TIER_RE,
        required_columns=(
            "Tier",
            "Purpose",
            "Example",
            "Requirement IDs",
            "Acceptance IDs",
            "Test IDs",
            "Evidence IDs",
            "Status",
        ),
        status_column="Status",
        statuses=TEST_STATUSES,
        not_applicable_reason_column="Reason",
    )
    errors.extend(tier_errors)

    seen_tiers_lower = {tier.lower() for tier in (seen_tiers or set())}
    append_missing(
        errors,
        "tiers",
        declared_tiers,
        seen_tiers_lower,
        source="test tier table",
    )
    undeclared_tiers = sorted(seen_tiers_lower - declared_tiers)
    if undeclared_tiers:
        errors.append("test tier table: undeclared tier(s): " + ", ".join(undeclared_tiers))

    for label, column in (
        ("test IDs", "Test IDs"),
        ("evidence", "Evidence IDs"),
        ("requirements", "Requirement IDs"),
        ("acceptance", "Acceptance IDs"),
    ):
        append_missing(
            errors,
            label,
            declared[label],
            mapped[column],
            source="test tier table",
        )

    return errors


def validate_example(repo: str | Path = ".") -> list[str]:
    file = Path(repo) / "docs/factory/tdd-example.md"
    if not file.exists():
        return [f"missing file: {file}"]
    return validate_spec(file.read_text(encoding="utf-8"))


def main() -> int:
    errors = validate_example(".")
    if errors:
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print("OK: docs/factory/tdd-example.md is valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
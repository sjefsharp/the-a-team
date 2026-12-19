#!/usr/bin/env python3
"""Validate a Behavior-Driven Development scenario fixture and traceability.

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
    "Scenarios",
    "Evidence",
)

SCN_RE = re.compile(r"\bSCN-\d{3}\b")
REQ_ID_RE = re.compile(r"\b(?:FR|NFR)-\d{3}\b")
AC_RE = re.compile(r"\bAC-\d{3}\b")
EVIDENCE_RE = re.compile(r"\b(?:TEST|REVIEW|OBS|RUN)-\d{3}\b")

SCENARIO_HEADER = [
    "Scenario ID",
    "Given",
    "When",
    "Then",
    "Requirement IDs",
    "Acceptance IDs",
    "Evidence IDs",
]

ID_PATTERNS = {
    "scenarios": (SCN_RE, "Scenarios"),
    "requirements": (REQ_ID_RE, "Requirements"),
    "acceptance": (AC_RE, "Acceptance"),
    "evidence": (EVIDENCE_RE, "Evidence"),
}
ID_MESSAGES = {
    "scenarios": "Scenarios must include at least one SCN-###",
    "requirements": "Requirements must include at least one FR-### or NFR-###",
    "acceptance": "Acceptance must include at least one AC-###",
    "evidence": "Evidence must include at least one TEST-###/REVIEW-###/OBS-###/RUN-###",
}


def validate_spec(text: str) -> list[str]:
    errors: list[str] = []
    metadata = parse_metadata(text)
    errors.extend(common_validator.metadata_errors(metadata, METADATA_KEYS))
    errors.extend(common_validator.version_status_errors(metadata))

    declared = common_validator.declared_ids(metadata, ID_PATTERNS)
    errors.extend(common_validator.at_least_one_errors(declared, ID_MESSAGES))

    declared_by_column = {
        "Requirement IDs": declared["requirements"],
        "Acceptance IDs": declared["acceptance"],
        "Evidence IDs": declared["evidence"],
    }

    scenario_errors, seen_scenarios, mapped = common_validator.table_rows_errors(
        text,
        SCENARIO_HEADER,
        {
            "Requirement IDs": REQ_ID_RE,
            "Acceptance IDs": AC_RE,
            "Evidence IDs": EVIDENCE_RE,
        },
        declared_by_column,
        row_label="scenario",
        primary_column="Scenario ID",
        primary_pattern=SCN_RE,
        required_columns=(
            "Given",
            "When",
            "Then",
            "Requirement IDs",
            "Acceptance IDs",
            "Evidence IDs",
        ),
    )
    errors.extend(scenario_errors)
    append_missing(
        errors,
        "scenarios",
        declared["scenarios"],
        seen_scenarios or set(),
        source="scenario table",
    )
    for label, column in (
        ("requirements", "Requirement IDs"),
        ("acceptance", "Acceptance IDs"),
        ("evidence", "Evidence IDs"),
    ):
        append_missing(
            errors,
            label,
            declared[label],
            mapped[column],
            source="scenario table",
        )

    undeclared_scenarios = sorted((seen_scenarios or set()) - declared["scenarios"])
    if undeclared_scenarios:
        errors.append(
            "scenario table: undeclared scenario(s): " + ", ".join(undeclared_scenarios)
        )

    return errors


def validate_example(repo: str | Path = ".") -> list[str]:
    file = Path(repo) / "docs/factory/bdd-example.md"
    if not file.exists():
        return [f"missing file: {file}"]
    return validate_spec(file.read_text(encoding="utf-8"))


def main() -> int:
    errors = validate_example(".")
    if errors:
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print("OK: docs/factory/bdd-example.md is valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
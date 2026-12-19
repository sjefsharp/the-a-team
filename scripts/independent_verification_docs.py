#!/usr/bin/env python3
"""Validate an Independent Verification & Quality Gates example.

This is a structural check. It does not prove semantic completeness or necessity.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import common_validator
from table_docs import append_missing, parse_metadata, parse_table

METADATA_KEYS = (
    "Name",
    "Version",
    "Status",
    "Owner",
    "Review Route",
    "Self Merge Limit",
    "Quality Gates",
    "Evidence Schema",
)

VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
EVIDENCE_RE = re.compile(r"\b(?:TEST|REVIEW|OBS|RUN)-\d{3}\b")
STATUSES = {"pass", "fail", "not-applicable", "resolved", "success", "draft"}

GATE_HEADER = [
    "Gate",
    "Scope",
    "Tool/Check",
    "Required",
    "Evidence",
    "Approver",
]
EVIDENCE_HEADER = [
    "Evidence ID",
    "Type",
    "Source",
    "Linked To",
    "Status",
    "Validator",
]
REQUIRED_COLUMNS = (
    "Gate",
    "Scope",
    "Tool/Check",
    "Required",
    "Evidence",
    "Approver",
)
EVIDENCE_REQUIRED_COLUMNS = (
    "Evidence ID",
    "Type",
    "Source",
    "Linked To",
    "Status",
    "Validator",
)


def validate_spec(text: str) -> list[str]:
    errors: list[str] = []
    metadata = parse_metadata(text)
    errors.extend(common_validator.metadata_errors(metadata, METADATA_KEYS))
    errors.extend(common_validator.version_status_errors(metadata))

    for field in ("Review Route", "Self Merge Limit", "Quality Gates", "Evidence Schema"):
        if not metadata.get(field, "").strip():
            errors.append(f"{field} must not be empty")

    status = metadata.get("Status", "").strip("`")
    if status and status not in STATUSES:
        errors.append(
            "Status must be one of "
            f"{', '.join(sorted(STATUSES))}: {status}"
        )

    gate_errors, seen_gates = parse_table_and_duplicates(
        text, GATE_HEADER, REQUIRED_COLUMNS, "Gate"
    )
    errors.extend(gate_errors)
    duplicates = [gate for gate, rows in seen_gates.items() if len(rows) > 1]
    if duplicates:
        errors.append("duplicate gate(s): " + ", ".join(sorted(duplicates)))

    evidence_errors, seen_evidence = parse_table_and_duplicates(
        text, EVIDENCE_HEADER, EVIDENCE_REQUIRED_COLUMNS, "Evidence ID"
    )
    errors.extend(evidence_errors)
    for evidence_id, rows in seen_evidence.items():
        if not EVIDENCE_RE.fullmatch(evidence_id):
            errors.append(f"evidence ID must be TEST-###/REVIEW-###/OBS-###/RUN-###: {evidence_id}")
        if len(rows) > 1:
            errors.append(f"duplicate evidence ID: {evidence_id}")
        for row in rows:
            if row["Status"].strip("`") not in STATUSES:
                errors.append(
                    f"evidence Status must be one of "
                    f"{', '.join(sorted(STATUSES))}: {row['Status']}"
                )

    return errors


def parse_table_and_duplicates(
    text: str, header: list[str], required_columns: tuple[str, ...], id_column: str
) -> tuple[list[str], dict[str, list[dict[str, str]]]]:
    errors: list[str] = []
    rows, table_errors = parse_table(text, header)
    errors.extend(table_errors)
    seen: dict[str, list[dict[str, str]]] = {}
    for row in rows:
        if "__column_error__" in row:
            errors.append("row has the wrong number of columns")
            continue
        id_value = row[id_column].strip()
        if id_value:
            seen.setdefault(id_value, []).append(row)
        for column in required_columns:
            if column not in header:
                continue
            if not row.get(column, "").strip():
                errors.append(f"row: {column} must not be empty")
    return errors, seen


def validate_example(repo: str | Path = ".") -> list[str]:
    file = Path(repo) / "docs/factory/independent-verification-example.md"
    if not file.exists():
        return [f"missing file: {file}"]
    return validate_spec(file.read_text(encoding="utf-8"))


def main() -> int:
    errors = validate_example(".")
    if errors:
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print("OK: docs/factory/independent-verification-example.md is valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
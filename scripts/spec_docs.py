#!/usr/bin/env python3
"""Validate a Markdown specification fixture and its traceability tables.

This is a structural check. It does not prove semantic completeness or necessity.
"""

from __future__ import annotations

import re
import sys
from datetime import date
from pathlib import Path

from table_docs import id_set, parse_metadata, parse_table, split_row, is_separator

METADATA_KEYS = (
    "Name",
    "Version",
    "Status",
    "Owner",
    "Source/brief",
    "Requirements",
    "Acceptance",
)

VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
ID_RE = re.compile(r"\b(?:FR|NFR)-\d{3}\b")
AC_RE = re.compile(r"\bAC-\d{3}\b")
EVIDENCE_RE = re.compile(r"\b(?:TEST|REVIEW|OBS|RUN)-\d{3}\b")
STATUSES = {"draft", "approved", "superseded"}

ACCEPTANCE_HEADER = [
    "Spec section",
    "Requirement IDs",
    "Acceptance IDs",
    "Evidence IDs",
    "Status",
]
CHANGE_HEADER = ["Version", "Date", "Change", "Reason", "Evidence"]


def validate_spec(text: str) -> list[str]:
    errors: list[str] = []
    metadata = parse_metadata(text)

    for key in METADATA_KEYS:
        if key not in metadata or not metadata[key]:
            errors.append(f"missing metadata: {key}")

    version = metadata.get("Version", "")
    if version and not VERSION_RE.match(version):
        errors.append(f"Version must be major.minor.patch (not latest): {version}")

    status = metadata.get("Status", "").strip("`")
    if status and status not in STATUSES:
        errors.append(f"Status must be one of {', '.join(sorted(STATUSES))}: {status}")

    requirements = metadata.get("Requirements", "")
    acceptance = metadata.get("Acceptance", "")
    declared_req_ids = id_set(ID_RE, requirements)
    declared_ac_ids = id_set(AC_RE, acceptance)
    if not declared_req_ids:
        errors.append("Requirements must include at least one FR-### or NFR-###")
    if not declared_ac_ids:
        errors.append("Acceptance must include at least one AC-###")

    acceptance_rows, acceptance_errors = parse_table(text, ACCEPTANCE_HEADER)
    errors.extend(acceptance_errors)
    if acceptance_rows:
        mapped_req_ids: set[str] = set()
        mapped_ac_ids: set[str] = set()
        for row in acceptance_rows:
            if "__column_error__" in row:
                errors.append("acceptance-mapping row has the wrong number of columns")
                continue
            requirement_ids = row["Requirement IDs"]
            acceptance_ids = row["Acceptance IDs"]
            evidence_ids = row["Evidence IDs"]
            row_req_ids = id_set(ID_RE, requirement_ids)
            row_ac_ids = id_set(AC_RE, acceptance_ids)
            mapped_req_ids.update(row_req_ids)
            mapped_ac_ids.update(row_ac_ids)
            if row["Status"].strip("`") not in STATUSES:
                errors.append(
                    f"acceptance-mapping status must be one of "
                    f"{', '.join(sorted(STATUSES))}: {row['Status']}"
                )
            if not row_req_ids:
                errors.append("acceptance-mapping row: missing FR-###/NFR-###")
            if not row_ac_ids:
                errors.append("acceptance-mapping row: missing AC-###")
            unknown_req = sorted(row_req_ids - declared_req_ids)
            if unknown_req:
                errors.append(
                    "acceptance-mapping row: undeclared requirement(s): "
                    + ", ".join(unknown_req)
                )
            unknown_ac = sorted(row_ac_ids - declared_ac_ids)
            if unknown_ac:
                errors.append(
                    "acceptance-mapping row: undeclared acceptance(s): "
                    + ", ".join(unknown_ac)
                )
            if not EVIDENCE_RE.search(evidence_ids):
                errors.append(
                    f"acceptance-mapping row: missing TEST-###/REVIEW-###/"
                    f"OBS-###/RUN-###"
                )

        missing_req = sorted(declared_req_ids - mapped_req_ids)
        if missing_req:
            errors.append(
                "requirements missing from acceptance mapping: "
                + ", ".join(missing_req)
            )
        missing_ac = sorted(declared_ac_ids - mapped_ac_ids)
        if missing_ac:
            errors.append(
                "acceptance criteria missing from mapping: "
                + ", ".join(missing_ac)
            )

    change_rows, change_errors = parse_table(text, CHANGE_HEADER)
    errors.extend(change_errors)
    if change_rows:
        for row in change_rows:
            if "__column_error__" in row:
                errors.append("change-history row has the wrong number of columns")
                continue
            if not VERSION_RE.match(row["Version"]):
                errors.append(f"change-history version must be major.minor.patch: {row['Version']}")
            if not DATE_RE.fullmatch(row["Date"]):
                errors.append(f"change-history date must be YYYY-MM-DD: {row['Date']}")
            else:
                try:
                    date.fromisoformat(row["Date"])
                except ValueError:
                    errors.append(
                        f"change-history date must be a real YYYY-MM-DD: {row['Date']}"
                    )
            if not row["Change"].strip():
                errors.append("change-history row: Change must not be empty")
            if not row["Reason"].strip():
                errors.append("change-history row: Reason must not be empty")
            if not EVIDENCE_RE.search(row["Evidence"]):
                errors.append(
                    f"change-history row: missing TEST-###/REVIEW-###/"
                    f"OBS-###/RUN-###"
                )

    return errors


def validate_example(repo: str | Path = ".") -> list[str]:
    file = Path(repo) / "docs/factory/spec-example.md"
    if not file.exists():
        return [f"missing file: {file}"]
    return validate_spec(file.read_text(encoding="utf-8"))


def main() -> int:
    errors = validate_example(".")
    if errors:
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print("OK: docs/factory/spec-example.md is valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
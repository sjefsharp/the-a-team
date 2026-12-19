#!/usr/bin/env python3
"""Shared validation helpers for Markdown fixture validators.

These helpers keep the per-artifact validators thin and avoid repeating the
same metadata/version/status/declared-ID/table-row checks in every script.
"""

from __future__ import annotations

import re
from typing import Any

from table_docs import append_missing, append_undeclared, id_set, parse_table

VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
DEFAULT_STATUSES = {"draft", "approved", "superseded"}
FIT_STATUSES = {"pass", "fail", "not-applicable"}


def metadata_errors(metadata: dict[str, str], required_keys: tuple[str, ...]) -> list[str]:
    errors: list[str] = []
    for key in required_keys:
        if key not in metadata or not metadata[key]:
            errors.append(f"missing metadata: {key}")
    return errors


def version_status_errors(
    metadata: dict[str, str],
    statuses: set[str] | None = None,
) -> list[str]:
    allowed = statuses or DEFAULT_STATUSES
    errors: list[str] = []
    version = metadata.get("Version", "")
    if version and not VERSION_RE.match(version):
        errors.append(f"Version must be major.minor.patch: {version}")
    status = metadata.get("Status", "").strip("`")
    if status and status not in allowed:
        errors.append(
            f"Status must be one of {', '.join(sorted(allowed))}: {status}"
        )
    return errors


def declared_ids(
    metadata: dict[str, str], columns: dict[str, tuple[re.Pattern[str], str]]
) -> dict[str, set[str]]:
    declared: dict[str, set[str]] = {}
    for label, (pattern, key) in columns.items():
        declared[label] = id_set(pattern, metadata.get(key, ""))
    return declared


def at_least_one_errors(declared: dict[str, set[str]], messages: dict[str, str]) -> list[str]:
    errors: list[str] = []
    for label, ids in declared.items():
        if not ids:
            errors.append(messages[label])
    return errors


def table_rows_errors(
    text: str,
    header: list[str],
    column_patterns: dict[str, re.Pattern[str]],
    declared_by_column: dict[str, set[str]],
    row_label: str = "row",
    primary_column: str | None = None,
    primary_pattern: re.Pattern[str] | None = None,
    required_columns: tuple[str, ...] = (),
    status_column: str | None = None,
    statuses: set[str] | None = None,
    not_applicable_reason_column: str | None = None,
) -> tuple[list[str], set[str] | None, dict[str, set[str]]]:
    errors: list[str] = []
    rows, table_errors = parse_table(text, header)
    errors.extend(table_errors)
    seen_primary: set[str] = set()
    mapped: dict[str, set[str]] = {column: set() for column in column_patterns}

    for row in rows:
        if "__column_error__" in row:
            errors.append(f"{row_label} has the wrong number of columns")
            continue

        for column, pattern in column_patterns.items():
            ids = id_set(pattern, row[column])
            mapped[column].update(ids)
            append_undeclared(
                errors,
                column,
                ids,
                declared_by_column.get(column, set()),
                prefix=f"{row_label} row",
            )
            if column in required_columns and not ids:
                errors.append(
                    f"{row_label} row: {column} must contain IDs"
                )

        if primary_column and primary_pattern is not None:
            primary_id = row[primary_column]
            if not primary_pattern.fullmatch(primary_id):
                errors.append(
                    f"{primary_column} must match {primary_pattern.pattern}: {primary_id}"
                )
            if primary_id in seen_primary:
                errors.append(f"duplicate {primary_column}: {primary_id}")
            seen_primary.add(primary_id)

        for column in required_columns:
            if column not in column_patterns and not row.get(column, "").strip():
                errors.append(f"{row_label} row: {column} must not be empty")

        if status_column and statuses is not None:
            status = row[status_column].strip("`")
            if status not in statuses:
                errors.append(
                    f"{row_label} row: Status must be one of "
                    f"{', '.join(sorted(statuses))}: {row[status_column]}"
                )
            if (
                not_applicable_reason_column
                and status == "not-applicable"
                and not row.get(not_applicable_reason_column, "").strip()
            ):
                errors.append(
                    f"{row_label} row: not-applicable requires a Reason"
                )

    return errors, seen_primary if primary_column else None, mapped


METADATA_VALIDATORS = [
    "metadata_errors",
    "version_status_errors",
    "declared_ids",
    "at_least_one_errors",
    "table_rows_errors",
    "VERSION_RE",
    "DEFAULT_STATUSES",
    "FIT_STATUSES",
]
__all__ = METADATA_VALIDATORS
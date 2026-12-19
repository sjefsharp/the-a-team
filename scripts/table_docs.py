#!/usr/bin/env python3
"""Shared Markdown table helpers for spec and product-engineering validators."""

from __future__ import annotations

import re


def split_row(line: str) -> list[str]:
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|"):
        text = text[:-1]
    return [cell.strip().replace("\\|", "|") for cell in re.split(r"(?<!\\)\|", text)]


def is_separator(cells: list[str]) -> bool:
    return all(set(cell) <= set("-: ") for cell in cells)


def parse_table(
    text: str, header: list[str]
) -> tuple[list[dict[str, str]], list[str]]:
    lines = text.splitlines()
    header_idx: int | None = None
    for index, line in enumerate(lines):
        if line.strip().startswith("|") and split_row(line) == header:
            header_idx = index
            break
    if header_idx is None:
        return [], [
            "missing table with columns: " + " | ".join(header)
        ]

    rows: list[dict[str, str]] = []
    index = header_idx + 1
    if index < len(lines) and lines[index].strip().startswith("|"):
        if not is_separator(split_row(lines[index])):
            return [], ["missing separator row after table header"]
        index += 1

    while index < len(lines) and lines[index].strip().startswith("|"):
        cells = split_row(lines[index])
        if len(cells) != len(header):
            rows.append({column: "" for column in header})
            rows[-1]["__column_error__"] = "wrong column count"
        else:
            rows.append(dict(zip(header, cells)))
        index += 1

    if not rows:
        return [], ["table has no data rows"]
    return rows, []


def parse_metadata(text: str) -> dict[str, str]:
    metadata: dict[str, str] = {}
    for line in text.splitlines():
        if line.strip().startswith("## "):
            break
        if ":" in line:
            key, value = line.split(":", 1)
            metadata[key.strip()] = value.strip()
    return metadata


def id_set(pattern: re.Pattern[str], text: str) -> set[str]:
    return set(pattern.findall(text))


def append_undeclared(
    errors: list[str],
    label: str,
    actual: set[str],
    declared: set[str],
    prefix: str = "row",
) -> None:
    extra = sorted(actual - declared)
    if extra:
        errors.append(f"{prefix}: undeclared {label}(s): " + ", ".join(extra))


def append_missing(
    errors: list[str],
    label: str,
    expected: set[str],
    actual: set[str],
    source: str = "table",
) -> None:
    missing = sorted(expected - actual)
    if missing:
        errors.append(f"{label} missing from {source}: " + ", ".join(missing))


def validate_table(
    text: str,
    header: list[str],
    required_columns: tuple[str, ...],
    id_column: str | None = None,
    id_pattern: re.Pattern[str] | None = None,
    statuses: set[str] | None = None,
    status_column: str | None = None,
) -> tuple[list[str], dict[str, list[dict[str, str]]]]:
    """Validate table structure, required cells, duplicate IDs, and ID/status formats."""
    errors: list[str] = []
    rows, table_errors = parse_table(text, header)
    errors.extend(table_errors)
    seen: dict[str, list[dict[str, str]]] = {}
    for row in rows:
        if "__column_error__" in row:
            errors.append("row has the wrong number of columns")
            continue
        if id_column:
            id_value = row[id_column].strip()
            if id_value:
                seen.setdefault(id_value, []).append(row)
                if id_pattern and not id_pattern.fullmatch(id_value):
                    errors.append(
                        f"{id_column} must match pattern: {id_value}"
                    )
        if status_column and statuses is not None:
            status = row[status_column].strip("`")
            if status and status not in statuses:
                errors.append(
                    f"{status_column} must be one of "
                    f"{', '.join(sorted(statuses))}: {status}"
                )
        for column in required_columns:
            if column not in header:
                continue
            if not row.get(column, "").strip():
                errors.append(f"row: {column} must not be empty")
    if id_column:
        duplicates = [ident for ident, rows in seen.items() if len(rows) > 1]
        if duplicates:
            errors.append(
                f"duplicate {id_column.lower()}(s): "
                + ", ".join(sorted(duplicates))
            )
    return errors, seen
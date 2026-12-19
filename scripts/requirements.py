#!/usr/bin/env python3
"""Validate Markdown requirements tables.

The table must contain the columns documented in docs/factory/REQUIREMENTS.md.
This is a structural check: it does not prove semantic necessity or completeness.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REQUIRED_COLUMNS = (
    "ID",
    "Type",
    "Statement",
    "Source",
    "Acceptance criteria",
    "Evidence IDs",
    "Status",
    "Ambiguity",
    "Testability",
)

ID_RE = re.compile(r"^(FR|NFR)-\d{3}$")
AC_RE = re.compile(r"\bAC-\d{3}\b")
EVIDENCE_RE = re.compile(r"\b(?:TEST|REVIEW|OBS|RUN)-\d{3}\b")
STATUSES = {"draft", "approved", "superseded"}
AMBIGUITIES = {"none", "low", "medium"}
TESTABILITY = {"yes", "partial"}


def split_row(line: str) -> list[str]:
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|"):
        text = text[:-1]
    return [cell.strip().replace("\\|", "|") for cell in re.split(r"(?<!\\)\|", text)]


def is_separator(cells: list[str]) -> bool:
    return all(set(cell) <= set("-: ") for cell in cells)


def parse_requirements_table(text: str) -> tuple[list[dict[str, str]], list[str]]:
    lines = text.splitlines()
    header_idx: int | None = None
    for index, line in enumerate(lines):
        if line.strip().startswith("|") and split_row(line) == list(REQUIRED_COLUMNS):
            header_idx = index
            break
    if header_idx is None:
        return [], [
            "missing requirements table with columns: "
            + ", ".join(REQUIRED_COLUMNS)
        ]

    rows: list[dict[str, str]] = []
    index = header_idx + 1
    if index < len(lines) and lines[index].strip().startswith("|"):
        cells = split_row(lines[index])
        if not is_separator(cells):
            return [], ["missing separator row after requirements table header"]
        index += 1

    while index < len(lines) and lines[index].strip().startswith("|"):
        cells = split_row(lines[index])
        if len(cells) != len(REQUIRED_COLUMNS):
            rows.append(
                {
                    "ID": "",
                    "Type": "",
                    "Statement": "",
                    "Source": "",
                    "Acceptance criteria": "",
                    "Evidence IDs": "",
                    "Status": "",
                    "Ambiguity": "",
                    "Testability": "",
                    "__column_error__": "wrong column count",
                }
            )
        else:
            rows.append(dict(zip(REQUIRED_COLUMNS, cells)))
        index += 1

    if not rows:
        return [], ["requirements table has no data rows"]
    return rows, []


def validate_text(text: str) -> list[str]:
    rows, errors = parse_requirements_table(text)
    if errors:
        return errors

    seen: set[str] = set()
    for row in rows:
        if "__column_error__" in row:
            errors.append("requirements row has the wrong number of columns")
            continue

        requirement_id = row["ID"]
        if not requirement_id:
            errors.append("row with empty ID")
            continue
        if requirement_id in seen:
            errors.append(f"duplicate ID: {requirement_id}")
        seen.add(requirement_id)

        if not ID_RE.match(requirement_id):
            errors.append(f"{requirement_id}: ID must match FR-### or NFR-###")
            continue

        expected_type = "functional" if requirement_id.startswith("FR-") else "non-functional"
        if row["Type"].lower() != expected_type:
            errors.append(
                f"{requirement_id}: Type must be '{expected_type}' "
                f"to match the ID prefix"
            )

        for column in ("Statement", "Source", "Acceptance criteria", "Evidence IDs"):
            if not row[column].strip():
                errors.append(f"{requirement_id}: {column} must not be empty")

        if row["Status"] not in STATUSES:
            errors.append(f"{requirement_id}: invalid Status '{row['Status']}'")
        if row["Ambiguity"] not in AMBIGUITIES:
            errors.append(
                f"{requirement_id}: Ambiguity must be one of "
                f"{', '.join(sorted(AMBIGUITIES))}"
            )
        if row["Testability"] not in TESTABILITY:
            errors.append(
                f"{requirement_id}: Testability must be one of "
                f"{', '.join(sorted(TESTABILITY))}"
            )

        if not AC_RE.search(row["Acceptance criteria"]):
            errors.append(f"{requirement_id}: Acceptance criteria must include AC-###")
        if not EVIDENCE_RE.search(row["Evidence IDs"]):
            errors.append(
                f"{requirement_id}: Evidence IDs must include "
                f"TEST-###/REVIEW-###/OBS-###/RUN-###"
            )

    return errors


def validate_example(repo: str | Path = ".") -> list[str]:
    file = Path(repo) / "docs/factory/requirements-example.md"
    if not file.exists():
        return [f"missing file: {file}"]
    return validate_text(file.read_text(encoding="utf-8"))


def main() -> int:
    errors = validate_example(".")
    if errors:
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print("OK: docs/factory/requirements-example.md is valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())

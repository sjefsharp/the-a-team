#!/usr/bin/env python3
"""Validate an Agent Customization Architecture example and manifest.

This is a structural check. It does not prove semantic completeness or necessity.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import common_validator
from table_docs import parse_metadata, validate_table

METADATA_KEYS = (
    "Name",
    "Version",
    "Status",
    "Owner",
    "Architecture Policy",
    "Versioning Model",
    "Discovery Rule",
    "Composition Rule",
    "Migration Path",
    "Deprecation Policy",
)

VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
CUSTOMIZATION_TYPES = {"profile", "skill", "hook", "instruction", "tool", "workflow", "manifest"}
CUSTOMIZATION_STATUSES = {"draft", "proposed", "adopted", "retired"}

MANIFEST_HEADER = [
    "ID",
    "Name",
    "Type",
    "Version",
    "Status",
    "Owner",
    "Triggers",
    "Load Rule",
    "Migration Path",
]
REQUIRED_COLUMNS = (
    "ID",
    "Name",
    "Type",
    "Version",
    "Status",
    "Owner",
    "Triggers",
    "Load Rule",
    "Migration Path",
)


def validate_spec(text: str) -> list[str]:
    errors: list[str] = []
    metadata = parse_metadata(text)
    errors.extend(common_validator.metadata_errors(metadata, METADATA_KEYS))

    version = metadata.get("Version", "").strip()
    if version and not VERSION_RE.fullmatch(version):
        errors.append(f"Version must be major.minor.patch: {version}")
    if not version:
        errors.append("Version is required")

    status = metadata.get("Status", "").strip("`")
    if status and status not in CUSTOMIZATION_STATUSES:
        errors.append(
            "Status must be one of "
            f"{', '.join(sorted(CUSTOMIZATION_STATUSES))}: {status}"
        )
    if not status:
        errors.append("Status is required")

    for field in (
        "Architecture Policy",
        "Versioning Model",
        "Discovery Rule",
        "Composition Rule",
        "Migration Path",
        "Deprecation Policy",
    ):
        if not metadata.get(field, "").strip():
            errors.append(f"{field} must not be empty")

    manifest_errors, seen = validate_table(
        text,
        MANIFEST_HEADER,
        REQUIRED_COLUMNS,
        id_column="ID",
        statuses=CUSTOMIZATION_STATUSES,
        status_column="Status",
    )
    errors.extend(manifest_errors)

    seen_pairs: set[tuple[str, str]] = set()
    for rows in seen.values():
        for row in rows:
            custom_type = row["Type"].strip()
            name = row["Name"].strip()
            row_version = row["Version"].strip()
            if row_version and not VERSION_RE.fullmatch(row_version):
                errors.append(
                    f"customization {row['ID']}: Version must be major.minor.patch: {row_version}"
                )
            if custom_type and custom_type not in CUSTOMIZATION_TYPES:
                errors.append(
                    f"type must be one of {', '.join(sorted(CUSTOMIZATION_TYPES))}: {custom_type}"
                )
            pair = (custom_type, name)
            if pair in seen_pairs:
                errors.append(f"duplicate customization (type, name): {pair}")
            seen_pairs.add(pair)
            if not row.get("Migration Path", "").strip():
                errors.append(f"customization {row['ID']}: Migration Path must not be empty")

    return errors


def validate_example(repo: str | Path = ".") -> list[str]:
    file = Path(repo) / "docs/factory/agent-customization-example.md"
    if not file.exists():
        return [f"missing file: {file}"]
    return validate_spec(file.read_text(encoding="utf-8"))


def main() -> int:
    errors = validate_example(".")
    if errors:
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print("OK: docs/factory/agent-customization-example.md is valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
#!/usr/bin/env python3
"""Validate a Visual Pull Request Description example.

This is a structural check. It does not prove semantic completeness or necessity.
"""

from __future__ import annotations

import sys
from pathlib import Path

import common_validator
from table_docs import parse_metadata

METADATA_KEYS = (
    "Name",
    "Version",
    "Status",
    "Owner",
    "Template Policy",
    "Evidence Schema",
)

REQUIRED_HEADINGS = (
    "## Summary",
    "## Purpose",
    "## Change Impact",
    "## Blast Radius",
    "## Risk",
    "## Validation Status",
    "## Residual Risks",
    "## Rollback Options",
    "## Visual Impact",
    "## Accessibility/Readability",
    "## Compliance Checklist",
)


def section_text(text: str, heading: str) -> str:
    lines = text.splitlines()
    start: int | None = None
    for index, line in enumerate(lines):
        if line.strip() == heading:
            start = index + 1
            break
    if start is None:
        return ""
    parts: list[str] = []
    for line in lines[start:]:
        if line.strip().startswith("## "):
            break
        parts.append(line)
    return "\n".join(parts).strip()


def validate_spec(text: str) -> list[str]:
    errors: list[str] = []
    metadata = parse_metadata(text)
    errors.extend(common_validator.metadata_errors(metadata, METADATA_KEYS))
    errors.extend(common_validator.version_status_errors(metadata))

    for field in ("Template Policy", "Evidence Schema"):
        if not metadata.get(field, "").strip():
            errors.append(f"{field} must not be empty")

    for heading in REQUIRED_HEADINGS:
        if f"\n{heading}\n" not in f"\n{text}\n":
            errors.append(f"missing section: {heading}")

    for heading in (
        "## Summary",
        "## Purpose",
        "## Change Impact",
        "## Blast Radius",
        "## Risk",
        "## Validation Status",
        "## Residual Risks",
        "## Rollback Options",
        "## Visual Impact",
        "## Accessibility/Readability",
        "## Compliance Checklist",
    ):
        if not section_text(text, heading):
            errors.append(f"{heading} must not be empty")

    compliance_section = section_text(text, "## Compliance Checklist")
    if "existing compliance checklist" not in compliance_section.lower():
        errors.append("must state that the existing compliance checklist is retained")

    return errors


def validate_example(repo: str | Path = ".") -> list[str]:
    file = Path(repo) / "docs/factory/pr-description-example.md"
    if not file.exists():
        return [f"missing file: {file}"]
    return validate_spec(file.read_text(encoding="utf-8"))


def main() -> int:
    errors = validate_example(".")
    if errors:
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print("OK: docs/factory/pr-description-example.md is valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
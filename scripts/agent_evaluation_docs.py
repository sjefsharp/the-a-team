#!/usr/bin/env python3
"""Validate an Agent Evaluation example and report fixture.

Structural check only. It does not prove effectiveness; it verifies that the
evaluation plan, metrics, drift/conflict detection, evidence retention, and
review gate are declared and non-empty.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import common_validator
from table_docs import parse_metadata

METADATA_KEYS = (
    "Name",
    "Version",
    "Status",
    "Owner",
    "Evaluation Policy",
    "Metrics",
    "Drift Detection",
    "Conflict Detection",
    "Evidence Retention",
    "Review Gate",
    "Sample Report",
)

VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
EVAL_STATUSES = {"draft", "proposed", "adopted", "retired"}

REQUIRED_SECTIONS = (
    "## Evaluation plan",
    "## Metrics",
    "## Drift detection",
    "## Conflict detection",
    "## Evidence retention",
    "## Review gate",
    "## Administrative overhead and reuse",
    "## Validation",
)


def section_body(text: str, heading: str) -> str:
    parts = text.split(heading + "\n", 1)
    if len(parts) < 2:
        return ""
    return parts[1].split("\n## ", 1)[0].strip()


def validate_spec(text: str, repo: str | Path = ".") -> list[str]:
    errors: list[str] = []
    metadata = parse_metadata(text)
    errors.extend(common_validator.metadata_errors(metadata, METADATA_KEYS))

    version = metadata.get("Version", "").strip()
    if version and not VERSION_RE.fullmatch(version):
        errors.append(f"Version must be major.minor.patch: {version}")
    if not version:
        errors.append("Version is required")

    status = metadata.get("Status", "").strip("`")
    if status and status not in EVAL_STATUSES:
        errors.append(
            f"Status must be one of {', '.join(sorted(EVAL_STATUSES))}: {status}"
        )
    if not status:
        errors.append("Status is required")

    for field in (
        "Evaluation Policy",
        "Metrics",
        "Drift Detection",
        "Conflict Detection",
        "Evidence Retention",
        "Review Gate",
        "Sample Report",
    ):
        if not metadata.get(field, "").strip():
            errors.append(f"{field} must not be empty")

    sample_report = metadata.get("Sample Report", "").strip()
    if sample_report and not (Path(repo) / sample_report).exists():
        errors.append(f"sample report not found: {sample_report}")

    for heading in REQUIRED_SECTIONS:
        if heading not in text:
            errors.append(f"missing section: {heading}")
        elif not section_body(text, heading):
            errors.append(f"{heading} must not be empty")

    return errors


def validate_example(repo: str | Path = ".") -> list[str]:
    file = Path(repo) / "docs/factory/agent-evaluation-example.md"
    if not file.exists():
        return [f"missing file: {file}"]
    return validate_spec(file.read_text(encoding="utf-8"), repo=repo)


def main() -> int:
    errors = validate_example(".")
    if errors:
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print("OK: docs/factory/agent-evaluation-example.md is valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
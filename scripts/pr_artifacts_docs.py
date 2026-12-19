#!/usr/bin/env python3
"""Validate a Pull Request Artifacts example and artifact index.

This is a structural check. It does not scan artifact contents for secrets;
secret absence is enforced by security-gate/GitGuardian and human review.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import common_validator
from table_docs import append_undeclared, parse_metadata, validate_table

METADATA_KEYS = (
    "Name",
    "Version",
    "Status",
    "Owner",
    "Artifact Policy",
    "Evidence Schema",
)

VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
EVIDENCE_RE = re.compile(r"\b(?:TEST|REVIEW|OBS|RUN)-\d{3}\b")
PRIVACY_LEVELS = {"no secrets", "low", "sensitive-review"}
EVIDENCE_STATUSES = {"pass", "fail", "not-applicable", "resolved", "success"}

ARTIFACT_HEADER = [
    "Artifact",
    "Source",
    "Lifecycle",
    "Privacy",
    "Evidence IDs",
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
    "Artifact",
    "Source",
    "Lifecycle",
    "Privacy",
    "Evidence IDs",
)


def validate_spec(text: str) -> list[str]:
    errors: list[str] = []
    metadata = parse_metadata(text)
    errors.extend(common_validator.metadata_errors(metadata, METADATA_KEYS))
    errors.extend(common_validator.version_status_errors(metadata))

    for field in ("Artifact Policy", "Evidence Schema"):
        if not metadata.get(field, "").strip():
            errors.append(f"{field} must not be empty")

    artifact_errors, seen_artifacts = validate_table(
        text,
        ARTIFACT_HEADER,
        REQUIRED_COLUMNS,
        id_column="Artifact",
    )
    errors.extend(artifact_errors)

    evidence_errors, seen_evidence = validate_table(
        text,
        EVIDENCE_HEADER,
        (
            "Evidence ID",
            "Type",
            "Source",
            "Linked To",
            "Status",
            "Validator",
        ),
        id_column="Evidence ID",
        id_pattern=EVIDENCE_RE,
        statuses=EVIDENCE_STATUSES,
        status_column="Status",
    )
    errors.extend(evidence_errors)
    declared_evidence = set(seen_evidence.keys())

    for rows in seen_artifacts.values():
        for row in rows:
            privacy = row["Privacy"].strip().lower()
            if privacy and privacy not in PRIVACY_LEVELS:
                errors.append(
                    f"privacy must be one of {', '.join(sorted(PRIVACY_LEVELS))}: {row['Privacy']}"
                )
            evidence_ids = set(EVIDENCE_RE.findall(row["Evidence IDs"]))
            if not evidence_ids:
                errors.append(
                    f"artifact row {row['Artifact']}: missing TEST-###/REVIEW-###/"
                    f"OBS-###/RUN-###"
                )
            append_undeclared(
                errors,
                "evidence ID",
                evidence_ids,
                declared_evidence,
                prefix="artifact row",
            )
    for evidence_id, rows in seen_evidence.items():
        if not EVIDENCE_RE.fullmatch(evidence_id):
            errors.append(
                f"evidence ID must be TEST-###/REVIEW-###/OBS-###/RUN-###: {evidence_id}"
            )
        for row in rows:
            if row["Status"].strip("`") not in EVIDENCE_STATUSES:
                errors.append(
                    f"evidence Status must be one of "
                    f"{', '.join(sorted(EVIDENCE_STATUSES))}: {row['Status']}"
                )

    return errors


def validate_example(repo: str | Path = ".") -> list[str]:
    file = Path(repo) / "docs/factory/pr-artifacts-example.md"
    if not file.exists():
        return [f"missing file: {file}"]
    return validate_spec(file.read_text(encoding="utf-8"))


def main() -> int:
    errors = validate_example(".")
    if errors:
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print("OK: docs/factory/pr-artifacts-example.md is valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
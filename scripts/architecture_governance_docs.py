#!/usr/bin/env python3
"""Validate an Architecture Governance fixture and its traceability tables.

This is a structural check. It does not prove semantic completeness or necessity.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from table_docs import append_missing, parse_metadata
import common_validator

METADATA_KEYS = (
    "Name",
    "Version",
    "Status",
    "Owner",
    "Source/adr",
    "Principles",
    "Architecture Decisions",
    "Principle IDs",
    "Contract IDs",
    "Fitness Functions",
    "Evidence",
)

ADR_RE = re.compile(r"\bADR-\d{4}\b")
PRIN_RE = re.compile(r"\bPRIN-\d{3}\b")
CONT_RE = re.compile(r"\bCONT-\d{3}\b")
FIT_RE = re.compile(r"\bFIT-\d{3}\b")
EVIDENCE_RE = re.compile(r"\b(?:TEST|REVIEW|OBS|RUN)-\d{3}\b")

ARCH_TRACE_HEADER = [
    "Architecture Decision ID",
    "Principle IDs",
    "Contract IDs",
    "Evidence IDs",
]
FIT_HEADER = [
    "Fitness Function ID",
    "Quality Attribute",
    "Definition",
    "Status",
    "Evidence IDs",
    "Reason",
]

ID_PATTERNS = {
    "architecture decisions": (ADR_RE, "Architecture Decisions"),
    "principle IDs": (PRIN_RE, "Principle IDs"),
    "contract IDs": (CONT_RE, "Contract IDs"),
    "fitness functions": (FIT_RE, "Fitness Functions"),
    "evidence": (EVIDENCE_RE, "Evidence"),
}
ID_MESSAGES = {
    "architecture decisions": "Architecture Decisions must include at least one ADR-####",
    "principle IDs": "Principle IDs must include at least one PRIN-###",
    "contract IDs": "Contract IDs must include at least one CONT-###",
    "fitness functions": "Fitness Functions must include at least one FIT-###",
    "evidence": "Evidence must include at least one TEST-###/REVIEW-###/OBS-###/RUN-###",
}


def validate_spec(text: str) -> list[str]:
    errors: list[str] = []
    metadata = parse_metadata(text)
    errors.extend(common_validator.metadata_errors(metadata, METADATA_KEYS))
    errors.extend(common_validator.version_status_errors(metadata))

    declared = common_validator.declared_ids(metadata, ID_PATTERNS)
    declared_by_column = {
        "Principle IDs": declared["principle IDs"],
        "Contract IDs": declared["contract IDs"],
        "Evidence IDs": declared["evidence"],
        "Fitness Functions": declared["fitness functions"],
    }
    errors.extend(common_validator.at_least_one_errors(declared, ID_MESSAGES))

    arch_errors, seen_adrs, mapped_arch = common_validator.table_rows_errors(
        text,
        ARCH_TRACE_HEADER,
        {
            "Principle IDs": PRIN_RE,
            "Contract IDs": CONT_RE,
            "Evidence IDs": EVIDENCE_RE,
        },
        declared_by_column,
        row_label="architecture traceability",
        primary_column="Architecture Decision ID",
        primary_pattern=ADR_RE,
        required_columns=("Principle IDs", "Contract IDs", "Evidence IDs"),
    )
    errors.extend(arch_errors)
    append_missing(
        errors,
        "architecture decisions",
        declared["architecture decisions"],
        seen_adrs or set(),
        source="traceability table",
    )
    for label, column in (
        ("principle IDs", "Principle IDs"),
        ("contract IDs", "Contract IDs"),
        ("evidence", "Evidence IDs"),
    ):
        append_missing(
            errors,
            label,
            declared[label],
            mapped_arch[column],
            source="traceability table",
        )

    fit_errors, seen_fits, mapped_fit = common_validator.table_rows_errors(
        text,
        FIT_HEADER,
        {
            "Evidence IDs": EVIDENCE_RE,
        },
        declared_by_column,
        row_label="fitness function",
        primary_column="Fitness Function ID",
        primary_pattern=FIT_RE,
        required_columns=("Quality Attribute", "Definition", "Evidence IDs"),
        status_column="Status",
        statuses=common_validator.FIT_STATUSES,
        not_applicable_reason_column="Reason",
    )
    errors.extend(fit_errors)
    append_missing(
        errors,
        "fitness functions",
        declared["fitness functions"],
        seen_fits or set(),
        source="fitness table",
    )
    append_missing(
        errors,
        "evidence",
        declared["evidence"],
        mapped_fit["Evidence IDs"],
        source="fitness table",
    )

    undeclared_adrs = sorted((seen_adrs or set()) - declared["architecture decisions"])
    if undeclared_adrs:
        errors.append(
            "traceability table: undeclared architecture decision(s): "
            + ", ".join(undeclared_adrs)
        )
    undeclared_fits = sorted((seen_fits or set()) - declared["fitness functions"])
    if undeclared_fits:
        errors.append(
            "fitness table: undeclared fitness function(s): "
            + ", ".join(undeclared_fits)
        )

    return errors


def validate_example(repo: str | Path = ".") -> list[str]:
    file = Path(repo) / "docs/factory/architecture-governance-example.md"
    if not file.exists():
        return [f"missing file: {file}"]
    return validate_spec(file.read_text(encoding="utf-8"))


def main() -> int:
    errors = validate_example(".")
    if errors:
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print("OK: docs/factory/architecture-governance-example.md is valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
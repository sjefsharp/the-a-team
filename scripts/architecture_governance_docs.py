#!/usr/bin/env python3
"""Validate an Architecture Governance fixture and its traceability tables.

This is a structural check. It does not prove semantic completeness or necessity.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from table_docs import append_missing, append_undeclared, id_set, parse_metadata, parse_table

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

VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
ADR_RE = re.compile(r"\bADR-\d{4}\b")
PRIN_RE = re.compile(r"\bPRIN-\d{3}\b")
CONT_RE = re.compile(r"\bCONT-\d{3}\b")
FIT_RE = re.compile(r"\bFIT-\d{3}\b")
EVIDENCE_RE = re.compile(r"\b(?:TEST|REVIEW|OBS|RUN)-\d{3}\b")
STATUSES = {"pass", "fail", "not-applicable"}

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
]


def validate_spec(text: str) -> list[str]:
    errors: list[str] = []
    metadata = parse_metadata(text)

    for key in METADATA_KEYS:
        if key not in metadata or not metadata[key]:
            errors.append(f"missing metadata: {key}")

    version = metadata.get("Version", "")
    if version and not VERSION_RE.match(version):
        errors.append(f"Version must be major.minor.patch: {version}")

    status = metadata.get("Status", "").strip("`")
    if status and status not in {"draft", "approved", "superseded"}:
        errors.append(
            "Status must be one of draft, approved, superseded: "
            f"{status}"
        )

    declared_adrs = id_set(ADR_RE, metadata.get("Architecture Decisions", ""))
    declared_prins = id_set(PRIN_RE, metadata.get("Principle IDs", ""))
    declared_contracts = id_set(CONT_RE, metadata.get("Contract IDs", ""))
    declared_fits = id_set(FIT_RE, metadata.get("Fitness Functions", ""))
    declared_evidence = id_set(EVIDENCE_RE, metadata.get("Evidence", ""))

    if not declared_adrs:
        errors.append("Architecture Decisions must include at least one ADR-####")
    if not declared_prins:
        errors.append("Principle IDs must include at least one PRIN-###")
    if not declared_contracts:
        errors.append("Contract IDs must include at least one CONT-###")
    if not declared_fits:
        errors.append("Fitness Functions must include at least one FIT-###")
    if not declared_evidence:
        errors.append("Evidence must include at least one TEST-###/REVIEW-###/OBS-###/RUN-###")

    arch_rows, arch_errors = parse_table(text, ARCH_TRACE_HEADER)
    errors.extend(arch_errors)
    if arch_rows:
        seen_adrs: set[str] = set()
        for row in arch_rows:
            if "__column_error__" in row:
                errors.append("architecture traceability row has the wrong number of columns")
                continue
            adr_id = row["Architecture Decision ID"]
            if not ADR_RE.fullmatch(adr_id):
                errors.append(f"Architecture Decision ID must be ADR-####: {adr_id}")
            if adr_id in seen_adrs:
                errors.append(f"duplicate Architecture Decision ID: {adr_id}")
            seen_adrs.add(adr_id)

            row_prins = id_set(PRIN_RE, row["Principle IDs"])
            row_contracts = id_set(CONT_RE, row["Contract IDs"])
            row_evidence = id_set(EVIDENCE_RE, row["Evidence IDs"])
            append_undeclared(errors, "principle", row_prins, declared_prins, prefix="architecture traceability row")
            append_undeclared(errors, "contract", row_contracts, declared_contracts, prefix="architecture traceability row")
            append_undeclared(errors, "evidence", row_evidence, declared_evidence, prefix="architecture traceability row")
            if not row_prins or not row_contracts or not row_evidence:
                errors.append(
                    f"architecture traceability row {adr_id}: principle, contract, and evidence columns must contain IDs"
                )

        append_missing(errors, "architecture decisions", declared_adrs, seen_adrs, source="traceability table")

    fit_rows, fit_errors = parse_table(text, FIT_HEADER)
    errors.extend(fit_errors)
    if fit_rows:
        seen_fits: set[str] = set()
        for row in fit_rows:
            if "__column_error__" in row:
                errors.append("fitness function row has the wrong number of columns")
                continue
            fit_id = row["Fitness Function ID"]
            if not FIT_RE.fullmatch(fit_id):
                errors.append(f"Fitness Function ID must be FIT-###: {fit_id}")
            if fit_id in seen_fits:
                errors.append(f"duplicate Fitness Function ID: {fit_id}")
            seen_fits.add(fit_id)
            if not row["Quality Attribute"].strip():
                errors.append(f"fitness function row {fit_id}: Quality Attribute must not be empty")
            if not row["Definition"].strip():
                errors.append(f"fitness function row {fit_id}: Definition must not be empty")
            status = row["Status"].strip("`")
            if status not in STATUSES:
                errors.append(
                    "fitness function Status must be one of "
                    f"{', '.join(sorted(STATUSES))}: {row['Status']}"
                )
            if status == "not-applicable" and not row.get("Reason", "").strip():
                errors.append(f"fitness function row {fit_id}: not-applicable requires a Reason")
            row_evidence = id_set(EVIDENCE_RE, row["Evidence IDs"])
            append_undeclared(errors, "evidence", row_evidence, declared_evidence, prefix="fitness function row")
            if not row_evidence:
                errors.append(f"fitness function row {fit_id}: missing TEST-###/REVIEW-###/OBS-###/RUN-###")

        append_missing(errors, "fitness functions", declared_fits, seen_fits, source="fitness table")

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
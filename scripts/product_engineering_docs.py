#!/usr/bin/env python3
"""Validate a Product Engineering design/implementation/acceptance fixture.

This is a structural check. It does not prove semantic completeness or necessity.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

METADATA_KEYS = (
    "Name",
    "Version",
    "Status",
    "Owner",
    "Source/brief",
    "Requirements",
    "Design",
    "Implementation",
    "Acceptance",
    "Evidence",
)

VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
REQ_ID_RE = re.compile(r"\b(?:FR|NFR)-\d{3}\b")
DESIGN_ID_RE = re.compile(r"\bDES-\d{3}\b")
IMPL_ID_RE = re.compile(r"\bIMP-\d{3}\b")
AC_ID_RE = re.compile(r"\bAC-\d{3}\b")
EVIDENCE_RE = re.compile(r"\b(?:TEST|REVIEW|OBS|RUN)-\d{3}\b")
STATUSES = {"pass", "fail", "not-applicable"}

TRACE_HEADER = [
    "Source",
    "Requirement IDs",
    "Design IDs",
    "Implementation IDs",
    "Acceptance IDs",
    "Evidence IDs",
]
CHECK_HEADER = ["Check ID", "Area", "Status", "Evidence IDs"]


def split_row(line: str) -> list[str]:
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|"):
        text = text[:-1]
    return [cell.strip().replace("\\|", "|") for cell in re.split(r"(?<!\\)\|", text)]


def is_separator(cells: list[str]) -> bool:
    return all(set(cell) <= set("-: ") for cell in cells)


def parse_table(text: str, header: list[str]) -> tuple[list[dict[str, str]], list[str]]:
    lines = text.splitlines()
    header_idx: int | None = None
    for index, line in enumerate(lines):
        if line.strip().startswith("|") and split_row(line) == header:
            header_idx = index
            break
    if header_idx is None:
        return [], ["missing table with columns: " + " | ".join(header)]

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
    prefix: str = "traceability row",
) -> None:
    extra = sorted(actual - declared)
    if extra:
        errors.append(f"{prefix}: undeclared {label}(s): " + ", ".join(extra))


def append_missing(
    errors: list[str],
    label: str,
    expected: set[str],
    actual: set[str],
    source: str = "traceability",
) -> None:
    missing = sorted(expected - actual)
    if missing:
        errors.append(f"{label} missing from {source}: " + ", ".join(missing))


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

    declared_req_ids = id_set(REQ_ID_RE, metadata.get("Requirements", ""))
    declared_design_ids = id_set(DESIGN_ID_RE, metadata.get("Design", ""))
    declared_impl_ids = id_set(IMPL_ID_RE, metadata.get("Implementation", ""))
    declared_ac_ids = id_set(AC_ID_RE, metadata.get("Acceptance", ""))
    declared_evidence_ids = id_set(EVIDENCE_RE, metadata.get("Evidence", ""))

    if not declared_req_ids:
        errors.append("Requirements must include at least one FR-### or NFR-###")
    if not declared_design_ids:
        errors.append("Design must include at least one DES-###")
    if not declared_impl_ids:
        errors.append("Implementation must include at least one IMP-###")
    if not declared_ac_ids:
        errors.append("Acceptance must include at least one AC-###")
    if not declared_evidence_ids:
        errors.append("Evidence must include at least one TEST-###/REVIEW-###/OBS-###/RUN-###")

    trace_rows, trace_errors = parse_table(text, TRACE_HEADER)
    errors.extend(trace_errors)
    if trace_rows:
        mapped_req: set[str] = set()
        mapped_design: set[str] = set()
        mapped_impl: set[str] = set()
        mapped_ac: set[str] = set()
        mapped_evidence: set[str] = set()
        for row in trace_rows:
            if "__column_error__" in row:
                errors.append("traceability row has the wrong number of columns")
                continue
            if not row["Source"].strip():
                errors.append("traceability row: Source must not be empty")
            row_req = id_set(REQ_ID_RE, row["Requirement IDs"])
            row_design = id_set(DESIGN_ID_RE, row["Design IDs"])
            row_impl = id_set(IMPL_ID_RE, row["Implementation IDs"])
            row_ac = id_set(AC_ID_RE, row["Acceptance IDs"])
            row_evidence = id_set(EVIDENCE_RE, row["Evidence IDs"])
            mapped_req.update(row_req)
            mapped_design.update(row_design)
            mapped_impl.update(row_impl)
            mapped_ac.update(row_ac)
            mapped_evidence.update(row_evidence)
            for label, actual, declared in (
                ("requirement", row_req, declared_req_ids),
                ("design", row_design, declared_design_ids),
                ("implementation", row_impl, declared_impl_ids),
                ("acceptance", row_ac, declared_ac_ids),
                ("evidence", row_evidence, declared_evidence_ids),
            ):
                append_undeclared(errors, label, actual, declared)
            if not row_req or not row_design or not row_impl or not row_ac or not row_evidence:
                errors.append("traceability row: all ID columns must contain IDs")

        for label, expected, actual in (
            ("requirements", declared_req_ids, mapped_req),
            ("design IDs", declared_design_ids, mapped_design),
            ("implementation IDs", declared_impl_ids, mapped_impl),
            ("acceptance criteria", declared_ac_ids, mapped_ac),
            ("evidence IDs", declared_evidence_ids, mapped_evidence),
        ):
            append_missing(errors, label, expected, actual)

    check_rows, check_errors = parse_table(text, CHECK_HEADER)
    errors.extend(check_errors)
    if check_rows:
        seen_checks: set[str] = set()
        checklist_evidence: set[str] = set()
        for row in check_rows:
            if "__column_error__" in row:
                errors.append("checklist row has the wrong number of columns")
                continue
            check_id = row["Check ID"]
            if not DESIGN_ID_RE.fullmatch(check_id):
                errors.append(f"checklist Check ID must be DES-###: {check_id}")
            if check_id in seen_checks:
                errors.append(f"duplicate checklist check ID: {check_id}")
            seen_checks.add(check_id)
            if row["Status"].strip("`") not in STATUSES:
                errors.append(
                    "checklist Status must be one of "
                    f"{', '.join(sorted(STATUSES))}: {row['Status']}"
                )
            row_evidence = id_set(EVIDENCE_RE, row["Evidence IDs"])
            checklist_evidence.update(row_evidence)
            if not row_evidence:
                errors.append(
                    f"checklist row {check_id}: missing TEST-###/REVIEW-###/"
                    f"OBS-###/RUN-###"
                )
        append_undeclared(
            errors,
            "evidence",
            checklist_evidence,
            declared_evidence_ids,
            prefix="checklist",
        )
        append_missing(
            errors,
            "design IDs",
            declared_design_ids,
            seen_checks,
            source="checklist",
        )

    return errors


def validate_example(repo: str | Path = ".") -> list[str]:
    file = Path(repo) / "docs/factory/product-engineering-example.md"
    if not file.exists():
        return [f"missing file: {file}"]
    return validate_spec(file.read_text(encoding="utf-8"))


def main() -> int:
    errors = validate_example(".")
    if errors:
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print("OK: docs/factory/product-engineering-example.md is valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
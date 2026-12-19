#!/usr/bin/env python3
"""Tests for the Product Engineering fixture validator."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import product_engineering_docs  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]


class ProductEngineeringValidatorTests(unittest.TestCase):
    def base(self) -> str:
        return (ROOT / "docs/factory/product-engineering-example.md").read_text(encoding="utf-8")

    def assert_error(self, text: str, substring: str) -> None:
        self.assertTrue(
            any(substring in error for error in product_engineering_docs.validate_spec(text)),
            msg=substring,
        )

    def test_valid_example_passes(self) -> None:
        self.assertEqual(product_engineering_docs.validate_example(ROOT), [])

    def test_missing_requirement_metadata_fails(self) -> None:
        text = self.base().replace("Requirements: FR-001, NFR-001", "Requirements: none")
        self.assert_error(text, "Requirements must include")

    def test_undeclared_design_id_fails(self) -> None:
        text = self.base().replace(
            "| BR-001 | FR-001, NFR-001 | DES-001, DES-002, DES-003 |",
            "| BR-001 | FR-001, NFR-001 | DES-001, DES-002, DES-003, DES-004 |",
        )
        self.assert_error(text, "undeclared design(s): DES-004")

    def test_missing_design_coverage_fails(self) -> None:
        text = self.base().replace(
            "| BR-001 | FR-001, NFR-001 | DES-001, DES-002, DES-003 | IMP-001 |",
            "| BR-001 | FR-001, NFR-001 | DES-001, DES-002 | IMP-001 |",
        )
        self.assert_error(text, "DES-003")
        self.assert_error(text, "missing from traceability")

    def test_invalid_checklist_status_fails(self) -> None:
        text = self.base().replace(
            "| DES-001 | Mobile-first responsive layout | pass | RUN-001 |",
            "| DES-001 | Mobile-first responsive layout | done | RUN-001 |",
        )
        self.assert_error(text, "checklist Status must be one of")

    def test_missing_design_metadata_fails(self) -> None:
        text = self.base().replace("Design: DES-001, DES-002, DES-003", "Design: none")
        self.assert_error(text, "Design must include")

    def test_missing_implementation_metadata_fails(self) -> None:
        text = self.base().replace("Implementation: IMP-001", "Implementation: none")
        self.assert_error(text, "Implementation must include")

    def test_missing_acceptance_metadata_fails(self) -> None:
        text = self.base().replace(
            "Acceptance: AC-001, AC-002, AC-003",
            "Acceptance: none",
        )
        self.assert_error(text, "Acceptance must include")

    def test_missing_evidence_metadata_fails(self) -> None:
        text = self.base().replace(
            "Evidence: TEST-001, REVIEW-001, RUN-001",
            "Evidence: none",
        )
        self.assert_error(text, "Evidence must include")

    def test_missing_traceability_table_fails(self) -> None:
        text = self.base().replace(
            "| Source | Requirement IDs | Design IDs | Implementation IDs | Acceptance IDs | Evidence IDs |",
            "| Missing |",
        )
        self.assert_error(text, "missing table with columns")

    def test_missing_checklist_table_fails(self) -> None:
        text = self.base().replace(
            "| Check ID | Area | Status | Evidence IDs |",
            "| Missing |",
        )
        self.assert_error(text, "missing table with columns")

    def test_duplicate_check_id_fails(self) -> None:
        text = self.base().replace(
            "| DES-002 | Keyboard/screen-reader accessibility | pass | REVIEW-001 |",
            "| DES-001 | Keyboard/screen-reader accessibility | pass | REVIEW-001 |",
        )
        self.assert_error(text, "duplicate checklist check ID: DES-001")

    def test_wrong_checklist_column_count_fails(self) -> None:
        text = self.base().replace(
            "| DES-001 | Mobile-first responsive layout | pass | RUN-001 |  |",
            "| DES-001 | Mobile-first responsive layout | pass | RUN-001 |  | extra |",
        )
        self.assert_error(text, "checklist row has the wrong number of columns")

    def test_not_applicable_requires_reason_fails(self) -> None:
        text = self.base().replace(
            "| DES-001 | Mobile-first responsive layout | pass | RUN-001 |  |",
            "| DES-001 | Mobile-first responsive layout | not-applicable | RUN-001 |  |",
        )
        self.assert_error(text, "not-applicable requires a Reason")

    def test_undeclared_evidence_fails(self) -> None:
        text = self.base().replace(
            "| DES-001 | Mobile-first responsive layout | pass | RUN-001 |  |",
            "| DES-001 | Mobile-first responsive layout | pass | RUN-004 |  |",
        )
        self.assert_error(text, "undeclared evidence(s): RUN-004")


if __name__ == "__main__":
    unittest.main()
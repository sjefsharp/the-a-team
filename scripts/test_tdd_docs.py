#!/usr/bin/env python3
"""Tests for the Test-Driven Development fixture validator."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tdd_docs  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]


class TDDValidatorTests(unittest.TestCase):
    def base(self) -> str:
        return (ROOT / "docs/factory/tdd-example.md").read_text(encoding="utf-8")

    def assert_error(self, text: str, substring: str) -> None:
        self.assertTrue(
            any(substring in error for error in tdd_docs.validate_spec(text)),
            msg=substring,
        )

    def test_valid_example_passes(self) -> None:
        self.assertEqual(tdd_docs.validate_example(ROOT), [])

    def test_missing_test_tiers_metadata_fails(self) -> None:
        text = self.base().replace("Test Tiers: unit, integration, contract, system, end-to-end, regression", "Test Tiers:")
        self.assert_error(text, "missing metadata: Test Tiers")

    def test_missing_requirements_metadata_fails(self) -> None:
        text = self.base().replace("Requirements: FR-001", "Requirements:")
        self.assert_error(text, "missing metadata: Requirements")

    def test_missing_acceptance_metadata_fails(self) -> None:
        text = self.base().replace("Acceptance: AC-001", "Acceptance:")
        self.assert_error(text, "missing metadata: Acceptance")

    def test_invalid_version_fails(self) -> None:
        text = self.base().replace("Version: 0.1.0", "Version: latest")
        self.assert_error(text, "Version must be major.minor.patch")

    def test_invalid_status_fails(self) -> None:
        text = self.base().replace("Status: draft", "Status: final")
        self.assert_error(text, "Status must be one of")

    def test_duplicate_tier_fails(self) -> None:
        text = self.base().replace(
            "| Integration | verify modules/workflows together | validator + table helper tests | FR-001 | AC-001 | TEST-002 | REVIEW-001 | pass |  |",
            "| Unit | verify modules/workflows together | validator + table helper tests | FR-001 | AC-001 | TEST-002 | REVIEW-001 | pass |  |",
        )
        self.assert_error(text, "duplicate Tier: Unit")

    def test_undeclared_tier_fails(self) -> None:
        text = self.base().replace(
            "Test Tiers: unit, integration, contract, system, end-to-end, regression",
            "Test Tiers: unit, integration",
        )
        self.assert_error(text, "undeclared tier(s): contract")

    def test_undeclared_test_id_fails(self) -> None:
        text = self.base().replace(
            "| Unit | verify a single function or module in isolation | scripts/test_spec_docs.py | FR-001 | AC-001 | TEST-001 | TEST-001 | pass |  |",
            "| Unit | verify a single function or module in isolation | scripts/test_spec_docs.py | FR-001 | AC-001 | TEST-999 | TEST-001 | pass |  |",
        )
        self.assert_error(text, "tier row: undeclared Test IDs(s): TEST-999")

    def test_undeclared_requirement_id_fails(self) -> None:
        text = self.base().replace(
            "| Unit | verify a single function or module in isolation | scripts/test_spec_docs.py | FR-001 | AC-001 | TEST-001 | TEST-001 | pass |  |",
            "| Unit | verify a single function or module in isolation | scripts/test_spec_docs.py | FR-999 | AC-001 | TEST-001 | TEST-001 | pass |  |",
        )
        self.assert_error(text, "tier row: undeclared Requirement IDs(s): FR-999")

    def test_undeclared_acceptance_id_fails(self) -> None:
        text = self.base().replace(
            "| Unit | verify a single function or module in isolation | scripts/test_spec_docs.py | FR-001 | AC-001 | TEST-001 | TEST-001 | pass |  |",
            "| Unit | verify a single function or module in isolation | scripts/test_spec_docs.py | FR-001 | AC-999 | TEST-001 | TEST-001 | pass |  |",
        )
        self.assert_error(text, "tier row: undeclared Acceptance IDs(s): AC-999")

    def test_unmapped_requirement_id_fails(self) -> None:
        text = self.base().replace("Requirements: FR-001", "Requirements: FR-001, FR-002")
        self.assert_error(text, "requirements missing from test tier table: FR-002")

    def test_unmapped_acceptance_id_fails(self) -> None:
        text = self.base().replace("Acceptance: AC-001", "Acceptance: AC-001, AC-002")
        self.assert_error(text, "acceptance missing from test tier table: AC-002")

    def test_tier_missing_purpose_fails(self) -> None:
        text = self.base().replace(
            "| Unit | verify a single function or module in isolation | scripts/test_spec_docs.py | FR-001 | AC-001 | TEST-001 | TEST-001 | pass |  |",
            "| Unit |  | scripts/test_spec_docs.py | FR-001 | AC-001 | TEST-001 | TEST-001 | pass |  |",
        )
        self.assert_error(text, "tier row: Purpose must not be empty")

    def test_invalid_tier_status_fails(self) -> None:
        text = self.base().replace(
            "| Unit | verify a single function or module in isolation | scripts/test_spec_docs.py | FR-001 | AC-001 | TEST-001 | TEST-001 | pass |  |",
            "| Unit | verify a single function or module in isolation | scripts/test_spec_docs.py | FR-001 | AC-001 | TEST-001 | TEST-001 | done |  |",
        )
        self.assert_error(text, "Status must be one of")

    def test_missing_tier_table_fails(self) -> None:
        text = self.base().replace(
            "| Tier | Purpose | Example | Requirement IDs | Acceptance IDs | Test IDs | Evidence IDs | Status | Reason |",
            "| Missing |",
        )
        self.assert_error(text, "missing table with columns")


if __name__ == "__main__":
    unittest.main()

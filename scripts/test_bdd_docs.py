#!/usr/bin/env python3
"""Tests for the Behavior-Driven Development scenario validator."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bdd_docs  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]


class BDDValidatorTests(unittest.TestCase):
    def base(self) -> str:
        return (ROOT / "docs/factory/bdd-example.md").read_text(encoding="utf-8")

    def assert_error(self, text: str, substring: str) -> None:
        self.assertTrue(
            any(substring in error for error in bdd_docs.validate_spec(text)),
            msg=substring,
        )

    def test_valid_example_passes(self) -> None:
        self.assertEqual(bdd_docs.validate_example(ROOT), [])

    def test_missing_scenarios_metadata_fails(self) -> None:
        text = self.base().replace("Scenarios: SCN-001, SCN-002", "Scenarios: none")
        self.assert_error(text, "Scenarios must include")

    def test_invalid_version_fails(self) -> None:
        text = self.base().replace("Version: 0.1.0", "Version: latest")
        self.assert_error(text, "Version must be major.minor.patch")

    def test_invalid_status_fails(self) -> None:
        text = self.base().replace("Status: draft", "Status: final")
        self.assert_error(text, "Status must be one of")

    def test_duplicate_scenario_id_fails(self) -> None:
        text = self.base().replace(
            "| SCN-002 | the user submits an invalid order | they submit the form | a validation error is shown | FR-001 | AC-001 | REVIEW-001 |",
            "| SCN-001 | the user submits an invalid order | they submit the form | a validation error is shown | FR-001 | AC-001 | REVIEW-001 |",
        )
        self.assert_error(text, "duplicate Scenario ID: SCN-001")

    def test_undeclared_trace_evidence_fails(self) -> None:
        text = self.base().replace(
            "| SCN-001 | the user is logged in | they submit a valid order | an order confirmation is created | FR-001 | AC-001 | TEST-001 |",
            "| SCN-001 | the user is logged in | they submit a valid order | an order confirmation is created | FR-999 | AC-001 | TEST-001 |",
        )
        self.assert_error(text, "scenario row: undeclared Requirement IDs(s): FR-999")

    def test_missing_scenario_from_table_fails(self) -> None:
        text = self.base().replace("Scenarios: SCN-001, SCN-002", "Scenarios: SCN-001, SCN-002, SCN-003")
        self.assert_error(text, "SCN-003")
        self.assert_error(text, "missing from scenario table")

    def test_scenario_missing_given_fails(self) -> None:
        text = self.base().replace(
            "| SCN-001 | the user is logged in | they submit a valid order | an order confirmation is created | FR-001 | AC-001 | TEST-001 |",
            "| SCN-001 |  | they submit a valid order | an order confirmation is created | FR-001 | AC-001 | TEST-001 |",
        )
        self.assert_error(text, "scenario row: Given must not be empty")

    def test_undeclared_scenario_id_fails(self) -> None:
        text = self.base().replace(
            "| SCN-002 | the user submits an invalid order | they submit the form | a validation error is shown | FR-001 | AC-001 | REVIEW-001 |",
            "| SCN-002 | the user submits an invalid order | they submit the form | a validation error is shown | FR-001 | AC-001 | REVIEW-001 |\n| SCN-999 | the user logs out | they click logout | the session ends | FR-001 | AC-001 | TEST-001 |",
        )
        self.assert_error(text, "undeclared scenario(s): SCN-999")


if __name__ == "__main__":
    unittest.main()
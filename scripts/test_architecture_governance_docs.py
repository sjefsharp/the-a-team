#!/usr/bin/env python3
"""Tests for the Architecture Governance fixture validator."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import architecture_governance_docs  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]


class ArchitectureGovernanceValidatorTests(unittest.TestCase):
    def base(self) -> str:
        return (ROOT / "docs/factory/architecture-governance-example.md").read_text(encoding="utf-8")

    def assert_error(self, text: str, substring: str) -> None:
        self.assertTrue(
            any(substring in error for error in architecture_governance_docs.validate_spec(text)),
            msg=substring,
        )

    def test_valid_example_passes(self) -> None:
        self.assertEqual(architecture_governance_docs.validate_example(ROOT), [])

    def test_missing_architecture_decisions_metadata_fails(self) -> None:
        text = self.base().replace(
            "Architecture Decisions: ADR-0001, ADR-0003, ADR-0004",
            "Architecture Decisions: none",
        )
        self.assert_error(text, "Architecture Decisions must include")

    def test_invalid_version_fails(self) -> None:
        text = self.base().replace("Version: 0.1.0", "Version: latest")
        self.assert_error(text, "Version must be major.minor.patch")

    def test_invalid_status_fails(self) -> None:
        text = self.base().replace("Status: draft", "Status: final")
        self.assert_error(text, "Status must be one of")

    def test_duplicate_adr_id_fails(self) -> None:
        text = self.base().replace(
            "| ADR-0003 | PRIN-002, PRIN-006 | CONT-002 | RUN-001 |",
            "| ADR-0001 | PRIN-002, PRIN-006 | CONT-002 | RUN-001 |",
        )
        self.assert_error(text, "duplicate Architecture Decision ID: ADR-0001")

    def test_undeclared_trace_evidence_fails(self) -> None:
        text = self.base().replace(
            "| ADR-0001 | PRIN-001, PRIN-002 | CONT-001 | REVIEW-001 |",
            "| ADR-0001 | PRIN-001, PRIN-002 | CONT-001 | REVIEW-999 |",
        )
        self.assert_error(text, "undeclared Evidence IDs(s): REVIEW-999")

    def test_missing_fitness_function_fails(self) -> None:
        text = self.base().replace(
            "Fitness Functions: FIT-001, FIT-002, FIT-003",
            "Fitness Functions: FIT-001, FIT-002, FIT-003, FIT-004",
        )
        self.assert_error(text, "FIT-004")
        self.assert_error(text, "missing from fitness table")

    def test_invalid_fitness_status_fails(self) -> None:
        text = self.base().replace(
            "| FIT-001 | Maintainability | Architecture decisions are documented in ADRs with traceable requirements and evidence | pass | REVIEW-001 |  |",
            "| FIT-001 | Maintainability | Architecture decisions are documented in ADRs with traceable requirements and evidence | done | REVIEW-001 |  |",
        )
        self.assert_error(text, "Status must be one of")

    def test_undeclared_fitness_evidence_fails(self) -> None:
        text = self.base().replace(
            "| FIT-001 | Maintainability | Architecture decisions are documented in ADRs with traceable requirements and evidence | pass | REVIEW-001 |  |",
            "| FIT-001 | Maintainability | Architecture decisions are documented in ADRs with traceable requirements and evidence | pass | REVIEW-999 |  |",
        )
        self.assert_error(text, "undeclared Evidence IDs(s): REVIEW-999")

    def test_missing_fitness_table_fails(self) -> None:
        text = self.base().replace(
            "| Fitness Function ID | Quality Attribute | Definition | Status | Evidence IDs |",
            "| Missing |",
        )
    def test_undeclared_architecture_decision_in_table_fails(self) -> None:
        text = self.base().replace(
            "| ADR-0004 | PRIN-003, PRIN-004 | CONT-003 | TEST-001 |",
            "| ADR-0004 | PRIN-003, PRIN-004 | CONT-003 | TEST-001 |\n| ADR-9999 | PRIN-001 | CONT-001 | REVIEW-001 |",
        )
        self.assert_error(text, "undeclared architecture decision(s): ADR-9999")

    def test_undeclared_fitness_function_in_table_fails(self) -> None:
        text = self.base().replace(
            "| FIT-003 | Accessibility | Accessibility/responsive decisions are linked to product engineering checks | pass | TEST-001 |  |",
            "| FIT-003 | Accessibility | Accessibility/responsive decisions are linked to product engineering checks | pass | TEST-001 |  |\n| FIT-999 | Security | x | pass | REVIEW-001 |  |",
        )
        self.assert_error(text, "undeclared fitness function(s): FIT-999")

    def test_not_applicable_with_reason_passes(self) -> None:
        text = self.base().replace(
            "| FIT-001 | Maintainability | Architecture decisions are documented in ADRs with traceable requirements and evidence | pass | REVIEW-001 |  |",
            "| FIT-001 | Maintainability | Architecture decisions are documented in ADRs with traceable requirements and evidence | not-applicable | REVIEW-001 | waived |",
        )
        self.assertEqual(architecture_governance_docs.validate_spec(text), [])


if __name__ == "__main__":
    unittest.main()
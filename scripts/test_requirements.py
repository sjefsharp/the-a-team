#!/usr/bin/env python3
"""Tests for the requirements Markdown validator."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import requirements  # noqa: E402


HEADER = (
    "| ID | Type | Statement | Source | Acceptance criteria | "
    "Evidence IDs | Status | Ambiguity | Testability |"
)
SEPARATOR = "|---|---|---|---|---|---|---|---|---|"


def validate_rows(rows: str) -> list[str]:
    return requirements.validate_text(f"{HEADER}\n{SEPARATOR}\n{rows}\n")


class RequirementsValidatorTests(unittest.TestCase):
    def test_valid_table(self) -> None:
        self.assertEqual(
            validate_rows(
                "| FR-001 | functional | <statement> | <source> | AC-001 | "
                "TEST-001 | approved | none | yes |"
            ),
            [],
        )

    def test_escaped_pipe_in_statement_is_valid(self) -> None:
        errors = validate_rows(
            "| FR-001 | functional | <statement> A \\| B | <source> | AC-001 | "
            "TEST-001 | approved | none | yes |"
        )
        self.assertEqual(errors, [])

    def test_short_or_four_digit_ids_fail(self) -> None:
        errors = validate_rows(
            "| FR-001 | functional | <statement> | <source> | AC-1 | "
            "TEST-1 | approved | none | yes |"
        )
        self.assertTrue(any("Acceptance criteria" in error for error in errors))
        self.assertTrue(any("Evidence IDs" in error for error in errors))

    def test_duplicate_id_fails(self) -> None:
        errors = validate_rows(
            "| FR-001 | functional | <statement> | <source> | AC-001 | "
            "TEST-001 | approved | none | yes |\n"
            "| FR-001 | functional | <statement> | <source> | AC-002 | "
            "TEST-002 | approved | none | yes |"
        )
        self.assertTrue(any("duplicate ID" in error for error in errors))

    def test_type_mismatch_fails(self) -> None:
        errors = validate_rows(
            "| FR-001 | non-functional | <statement> | <source> | AC-001 | "
            "TEST-001 | approved | none | yes |"
        )
        self.assertTrue(any("Type must be 'functional'" in error for error in errors))

    def test_missing_evidence_fails(self) -> None:
        errors = validate_rows(
            "| FR-001 | functional | <statement> | <source> | AC-001 | "
            "  | approved | none | yes |"
        )
        self.assertTrue(any("Evidence IDs" in error for error in errors))

    def test_high_ambiguity_fails(self) -> None:
        errors = validate_rows(
            "| FR-001 | functional | <statement> | <source> | AC-001 | "
            "TEST-001 | approved | high | yes |"
        )
        self.assertTrue(any("Ambiguity" in error for error in errors))

    def test_no_testability_fails(self) -> None:
        errors = validate_rows(
            "| FR-001 | functional | <statement> | <source> | AC-001 | "
            "TEST-001 | approved | none | no |"
        )
        self.assertTrue(any("Testability" in error for error in errors))


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Tests for the requirements Markdown validator."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import requirements  # noqa: E402


HEADER = (
    "| ID | Type | Statement | Source | Acceptance criteria | "
    "Evidence IDs | Status | Ambiguity | Testability |"
)
SEPARATOR = "|---|---|---|---|---|---|---|---|---|"


class RequirementsValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "requirements.md"
        self.addCleanup(self.temp.cleanup)

    def write(self, rows: str) -> None:
        self.path.write_text(f"{HEADER}\n{SEPARATOR}\n{rows}\n", encoding="utf-8")

    def test_valid_table(self) -> None:
        self.write(
            "| FR-001 | functional | <statement> | <source> | AC-001 | "
            "TEST-001 | approved | none | yes |"
        )
        self.assertEqual(requirements.validate_file(self.path), [])

    def test_duplicate_id_fails(self) -> None:
        self.write(
            "| FR-001 | functional | <statement> | <source> | AC-001 | "
            "TEST-001 | approved | none | yes |\n"
            "| FR-001 | functional | <statement> | <source> | AC-002 | "
            "TEST-002 | approved | none | yes |"
        )
        errors = requirements.validate_file(self.path)
        self.assertTrue(any("duplicate ID" in error for error in errors))

    def test_type_mismatch_fails(self) -> None:
        self.write(
            "| FR-001 | non-functional | <statement> | <source> | AC-001 | "
            "TEST-001 | approved | none | yes |"
        )
        errors = requirements.validate_file(self.path)
        self.assertTrue(any("Type must be 'functional'" in error for error in errors))

    def test_missing_evidence_fails(self) -> None:
        self.write(
            "| FR-001 | functional | <statement> | <source> | AC-001 | "
            "  | approved | none | yes |"
        )
        errors = requirements.validate_file(self.path)
        self.assertTrue(any("Evidence IDs" in error for error in errors))

    def test_high_ambiguity_fails(self) -> None:
        self.write(
            "| FR-001 | functional | <statement> | <source> | AC-001 | "
            "TEST-001 | approved | high | yes |"
        )
        errors = requirements.validate_file(self.path)
        self.assertTrue(any("Ambiguity" in error for error in errors))

    def test_no_testability_fails(self) -> None:
        self.write(
            "| FR-001 | functional | <statement> | <source> | AC-001 | "
            "TEST-001 | approved | none | no |"
        )
        errors = requirements.validate_file(self.path)
        self.assertTrue(any("Testability" in error for error in errors))


if __name__ == "__main__":
    unittest.main()

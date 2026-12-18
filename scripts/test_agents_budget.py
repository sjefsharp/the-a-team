#!/usr/bin/env python3
"""Tests for the read-only AGENTS.md budget report."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from agents_budget import build


class AgentsBudgetTests(unittest.TestCase):
    def report(self, lines: int) -> dict[str, object]:
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[1]) as tmp:
            root = Path(tmp) / "AGENTS.md"
            root.write_text("\n".join(f"line {index}" for index in range(1, lines + 1)) + "\n")
            return build(root)

    def test_headroom_allows_one_context_row(self) -> None:
        report = self.report(99)
        self.assertEqual(report["lines"], 99)
        self.assertEqual(report["headroom"], 1)
        self.assertTrue(report["can_add_context"])
        self.assertFalse(report["pressure"])

    def test_cap_has_no_context_headroom(self) -> None:
        report = self.report(100)
        self.assertEqual(report["lines"], 100)
        self.assertEqual(report["headroom"], 0)
        self.assertFalse(report["can_add_context"])
        self.assertTrue(report["pressure"])

    def test_counts_hyphenated_rule_ids(self) -> None:
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[1]) as tmp:
            root = Path(tmp) / "AGENTS.md"
            root.write_text(
                "### ROOT-SEC-001 — High-risk actions\n"
                "### ROOT-EDIT-001 — Reviewed changes\n",
                encoding="utf-8",
            )
            report = build(root)
            self.assertEqual(report["rule_ids"], ["ROOT-SEC-001", "ROOT-EDIT-001"])
            self.assertEqual(report["rule_count"], 2)


if __name__ == "__main__":
    unittest.main()
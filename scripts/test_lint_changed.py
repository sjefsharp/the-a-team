#!/usr/bin/env python3
"""Tests for the changed-file runner."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "lint_changed.py"


class LintChangedTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "sample.py"

    def write(self, text: str) -> None:
        self.path.write_text(text, encoding="utf-8")

    def run_lint(self, *extra: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--paths", str(self.path), *extra],
            text=True,
            capture_output=True,
            check=False,
            cwd=ROOT,
        )

    def test_strict_fails_on_low_value_comment(self) -> None:
        self.write("x = 1  # obvious\n")
        result = self.run_lint()
        self.assertEqual(result.returncode, 1)
        self.assertIn("low-value comment", result.stdout)

    def test_warn_passes(self) -> None:
        self.write("x = 1  # obvious\n")
        result = self.run_lint("--warn")
        self.assertEqual(result.returncode, 0)
        self.assertIn("low-value comment", result.stdout)

    def test_non_python_is_not_checked(self) -> None:
        self.path = Path(self.temp.name) / "README.md"
        self.write("# Title\n")
        result = self.run_lint()
        self.assertEqual(result.returncode, 0)

    def test_vendored_python_is_skipped(self) -> None:
        self.path = Path(self.temp.name) / "vendor" / "sample.py"
        self.path.parent.mkdir()
        self.write("x = 1  # obvious\n")
        result = self.run_lint()
        self.assertEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
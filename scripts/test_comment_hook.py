#!/usr/bin/env python3
"""Tests for the comment-policy post-tool hook."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "hooks" / "comment_policy_hook.py"


class CommentHookTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "sample.py"

    def run_hook(self, text: str) -> str:
        self.path.write_text(text, encoding="utf-8")
        payload = json.dumps(
            {"extra": {"tool_args": {"path": str(self.path)}}}
        )
        result = subprocess.run(
            [sys.executable, str(HOOK), "--repo", str(ROOT)],
            input=payload,
            text=True,
            capture_output=True,
            check=False,
        )
        return result.stdout

    def test_reports_low_value_comment(self) -> None:
        output = self.run_hook("x = 1  # obvious\n")
        self.assertIn("COMMENT POLICY FINDINGS", output)
        self.assertIn("low-value comment", output)

    def test_clean_file_outputs_nothing(self) -> None:
        output = self.run_hook("x = 1  # noqa: F401\n")
        self.assertEqual(output, "")


if __name__ == "__main__":
    unittest.main()
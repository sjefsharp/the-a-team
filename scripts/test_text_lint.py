#!/usr/bin/env python3
"""Tests for the deterministic language linter."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINTER = ROOT / "scripts" / "text_lint.py"


class TextLintTests(unittest.TestCase):
    def run_lint(self, text: str, *extra: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(LINTER), "--stdin", *extra],
            input=text,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_clean_text_passes_high(self) -> None:
        result = self.run_lint(
            "Use the command line to run the test.\n"
            "The test passes when the file exists.\n",
            "--fail-on", "high",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["status"], "none")
        self.assertEqual(payload["count"], 0)

    def test_ai_ism_is_high(self) -> None:
        result = self.run_lint(
            "I need to delve into the details.\n",
            "--fail-on", "high",
        )
        self.assertEqual(result.returncode, 1)
        payload = json.loads(result.stdout)
        rules = {finding["rule"]: finding for finding in payload["findings"]}
        self.assertIn("ai_ism", rules)
        self.assertEqual(rules["ai_ism"]["severity"], "high")

    def test_filler_is_warning_only(self) -> None:
        result = self.run_lint(
            "In order to proceed, run the command.\n",
            "--fail-on", "high",
        )
        self.assertEqual(result.returncode, 0)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["status"], "warning")
        self.assertTrue(any(f["rule"] == "filler" for f in payload["findings"]))

    def test_long_sentence(self) -> None:
        sentence = (
            "This is a sentence that is intentionally long enough to exceed the configured limit "
            "and therefore should be flagged by the linter when it runs on this example text so "
            "that the test can verify the behavior of the sentence length check without relying "
            "on a small threshold, which keeps the test focused on the high-severity path."
        )
        result = self.run_lint(sentence + "\n", "--fail-on", "high")
        self.assertEqual(result.returncode, 1)
        payload = json.loads(result.stdout)
        self.assertTrue(any(f["rule"] == "long_sentence" for f in payload["findings"]))

    def test_placeholder_and_url(self) -> None:
        text = "The next step is TODO.\nSee https://example.com for details.\n"
        result = self.run_lint(text, "--fail-on", "warning")
        self.assertEqual(result.returncode, 1)
        payload = json.loads(result.stdout)
        rules = {finding["rule"] for finding in payload["findings"]}
        self.assertIn("placeholder", rules)
        self.assertIn("placeholder_url", rules)

    def test_passive_voice_warning(self) -> None:
        result = self.run_lint("The file was created by the script.\n", "--fail-on", "warning")
        self.assertEqual(result.returncode, 1)
        payload = json.loads(result.stdout)
        self.assertTrue(any(f["rule"] == "passive_voice" for f in payload["findings"]))

    def test_multiple_questions_warning(self) -> None:
        text = "What is it? Why is it? How does it? Where is it?\n"
        result = self.run_lint(text, "--fail-on", "warning")
        self.assertEqual(result.returncode, 1)
        payload = json.loads(result.stdout)
        self.assertTrue(any(f["rule"] == "multiple_questions" for f in payload["findings"]))

    def test_code_block_is_skipped_for_prose_rules(self) -> None:
        text = "```\nTODO\n```\nUse the command line to run the test.\n"
        result = self.run_lint(text, "--fail-on", "warning")
        self.assertEqual(result.returncode, 0)
        payload = json.loads(result.stdout)
        self.assertFalse(any(f["rule"] == "placeholder" for f in payload["findings"]))

    def test_markdown_output(self) -> None:
        result = self.run_lint("I need to delve into the details.\n", "--format", "md")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Language lint", result.stdout)
        self.assertIn("ai_ism", result.stdout)


if __name__ == "__main__":
    unittest.main()
#!/usr/bin/env python3
"""Tests for the Python comment policy."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "comment_policy.py"


class CommentPolicyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "sample.py"

    def write(self, text: str) -> None:
        self.path.write_text(text, encoding="utf-8")

    def run_policy(self, *extra: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(self.path), *extra],
            text=True,
            capture_output=True,
            check=False,
        )

    def test_flags_low_value_comment(self) -> None:
        self.write("x = 1  # set x to one\n")
        result = self.run_policy()
        self.assertEqual(result.returncode, 1)
        self.assertIn("low-value comment", result.stdout)
        self.assertIn("set x to one", result.stdout)

    def test_allows_tool_directive(self) -> None:
        self.write("import os  # noqa: F401\n")
        self.assertEqual(self.run_policy().returncode, 0)

    def test_allows_typed_ignore(self) -> None:
        self.write("value = int('x')  # type: ignore[arg-type]\n")
        self.assertEqual(self.run_policy().returncode, 0)

    def test_allows_actionable_todo_with_ticket(self) -> None:
        self.write("# TODO(#123): fix the edge case\nx = 1\n")
        self.assertEqual(self.run_policy().returncode, 0)

    def test_bans_todo_without_owner_or_ticket(self) -> None:
        self.write("# TODO: fix this later\nx = 1\n")
        self.assertEqual(self.run_policy().returncode, 1)

    def test_allows_license_and_security_notes(self) -> None:
        self.write("# SPDX-License-Identifier: MIT\n# SECURITY: validate input\nx = 1\n")
        self.assertEqual(self.run_policy().returncode, 0)

    def test_allows_encoding_cookies(self) -> None:
        self.write("# coding: utf-8\nx = 1\n")
        self.assertEqual(self.run_policy().returncode, 0)
        self.write("# -*- coding: utf-8 -*-\nx = 1\n")
        self.assertEqual(self.run_policy().returncode, 0)

    def test_allows_license_header_continuation(self) -> None:
        self.write(
            "# Copyright 2026 Example\n"
            "# Permission is hereby granted, free of charge, to any person obtaining a copy\n"
            "# THE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND\n"
            "x = 1\n"
        )
        self.assertEqual(self.run_policy().returncode, 0)

    def test_allows_referenced_workaround(self) -> None:
        self.write(
            "# Workaround: avoid the old API https://example.com/issues/123\n"
            "x = 1\n"
        )
        self.assertEqual(self.run_policy().returncode, 0)

    def test_json_format(self) -> None:
        self.write("x = 1  # obvious\n")
        result = self.run_policy("--format", "json")
        self.assertEqual(result.returncode, 1)
        payload = json.loads(result.stdout)
        self.assertEqual(len(payload["violations"]), 1)
        self.assertEqual(payload["violations"][0]["line"], 1)

    def test_warn_exits_zero(self) -> None:
        self.write("x = 1  # obvious\n")
        self.assertEqual(self.run_policy("--warn").returncode, 0)


if __name__ == "__main__":
    unittest.main()
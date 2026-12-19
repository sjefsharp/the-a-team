#!/usr/bin/env python3
"""Tests for scripts/end_to_end_pilot.py."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import end_to_end_pilot  # noqa: E402


class EndToEndPilotTests(unittest.TestCase):
    def test_run_command_echo_ok(self) -> None:
        result = end_to_end_pilot.run_command(["echo", "ok"])
        self.assertEqual(result["returncode"], 0)
        self.assertTrue(result["passed"])
        self.assertIn("ok", result["stdout_tail"])

    def test_run_command_false(self) -> None:
        result = end_to_end_pilot.run_command(["false"])
        self.assertEqual(result["returncode"], 1)
        self.assertFalse(result["passed"])

    def test_build_evidence_custom_commands(self) -> None:
        commands = [
            {
                "stage": "sample stage",
                "command": ["echo", "pilot"],
                "evidence_id": "RUN-001",
                "notes": "sample",
            }
        ]
        evidence = end_to_end_pilot.build_evidence(".", commands)
        self.assertEqual(evidence["total_stages"], 1)
        self.assertEqual(evidence["failed_stages"], 0)
        self.assertEqual(evidence["stages"][0]["stage"], "sample stage")
        self.assertTrue(evidence["stages"][0]["passed"])

    def test_write_evidence_creates_file(self) -> None:
        evidence = end_to_end_pilot.build_evidence(
            ".",
            [{"stage": "sample stage", "command": ["true"], "evidence_id": "RUN-001", "notes": "n"}],
        )
        out = Path(self.tmpdir) / "evidence.md"
        end_to_end_pilot.write_evidence(evidence, out)
        self.assertTrue(out.exists())
        text = out.read_text(encoding="utf-8")
        self.assertIn("End-to-End Factory Validation — Pilot Evidence", text)
        self.assertIn("sample stage", text)

    def setUp(self) -> None:
        import tempfile

        self.tmpdir = Path(tempfile.mkdtemp(prefix="end-to-end-pilot-"))

    def tearDown(self) -> None:
        import shutil

        shutil.rmtree(self.tmpdir, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
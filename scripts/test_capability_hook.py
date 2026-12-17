#!/usr/bin/env python3
"""Tests for the capability mapping hook."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


HOOK = Path(__file__).resolve().parent / "capability_hook.py"


class CapabilityHookTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.state = self.root / "state"

    def tearDown(self) -> None:
        self.temp.cleanup()

    def run_hook(self, mode: str, payload: dict) -> dict:
        env = os.environ.copy()
        env["CAPABILITY_STATE_DIR"] = str(self.state)
        result = subprocess.run(
            [sys.executable, str(HOOK), mode, "--repo", str(self.repo)],
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            env=env,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout or "{}")

    def test_prompt_on_delegation_keyword(self) -> None:
        result = self.run_hook("prompt", {"extra": {"user_message": "delegate this to a new web bot"}})
        self.assertIn("Capability check", result.get("context", ""))

    def test_prompt_deduplicates_same_text(self) -> None:
        payload = {"extra": {"user_message": "delegate this to a new web bot"}}
        first = self.run_hook("prompt", payload)
        second = self.run_hook("prompt", payload)
        self.assertIn("Capability check", first.get("context", ""))
        self.assertEqual(second, {})

    def test_gap_writes_candidate(self) -> None:
        self.run_hook("gap", {"extra": {"tool_name": "gh", "error": "permission denied"}})
        data = json.loads((self.state / "capability-latest.json").read_text(encoding="utf-8"))
        self.assertEqual(data["tool"], "gh")
        self.assertIn("permission denied", data["error"])

    def test_observe_logs_metadata_only(self) -> None:
        self.run_hook("observe", {"extra": {"user_message": "done"}})
        events = [json.loads(line) for line in (self.state / "capability-events.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(events[-1]["event"], "post_llm")
        self.assertFalse(events[-1].get("response_text"))


if __name__ == "__main__":
    unittest.main()
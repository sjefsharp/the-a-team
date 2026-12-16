#!/usr/bin/env python3
"""Hook tests for the plain-language communication guard."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOOK = ROOT / "scripts" / "plain_language_hook.py"


class PlainLanguageHookTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.repo = Path(self.temp.name) / "repo"
        self.state = Path(self.temp.name) / "state"
        self.repo.mkdir()
        (self.repo / "scripts").mkdir()
        (self.repo / "scripts" / "text_lint.py").write_text(
            (ROOT / "scripts" / "text_lint.py").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        self.env = os.environ.copy()
        self.env["PLAIN_LANGUAGE_STATE_DIR"] = str(self.state)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def run_hook(self, mode: str, payload: dict) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(HOOK), mode, "--repo", str(self.repo)],
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            check=False,
            env=self.env,
        )

    def test_contract_corrects_high_severity_previous_response(self) -> None:
        result = self.run_hook(
            "contract",
            {
                "extra": {
                    "turn_id": "t1",
                    "conversation_history": [
                        {"role": "assistant", "content": "I need to delve into the details."}
                    ],
                }
            },
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("COMMUNICATION CONTRACT", result.stdout)
        self.assertIn("CORRECTION", result.stdout)
        state = json.loads((self.state / "plain-language-enforcement.json").read_text())
        self.assertEqual(state["corrections"], 1)

    def test_same_turn_does_not_repeat_contract(self) -> None:
        payload = {"extra": {"turn_id": "t2", "conversation_history": []}}
        first = self.run_hook("contract", payload)
        second = self.run_hook("contract", payload)
        self.assertIn("COMMUNICATION CONTRACT", first.stdout)
        self.assertEqual(second.stdout.strip(), "")

    def test_lint_writes_report(self) -> None:
        result = self.run_hook(
            "lint",
            {"extra": {"turn_id": "t3", "assistant_response": "Use the command line to run the test."}},
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "")
        latest = json.loads((self.state / "plain-language" / "latest.json").read_text())
        self.assertEqual(latest["status"], "none")
        self.assertEqual(latest["count"], 0)

    def test_file_lint_writes_report(self) -> None:
        sample = self.repo / "sample.md"
        sample.write_text("The next step is TODO.\n", encoding="utf-8")
        result = self.run_hook(
            "file-lint",
            {"extra": {"turn_id": "t4", "args": {"path": "sample.md"}}},
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        latest = json.loads((self.state / "plain-language" / "latest.json").read_text())
        self.assertEqual(latest["status"], "warning")
        self.assertTrue(any(f["rule"] == "placeholder" for f in latest["findings"]))

    def test_session_events(self) -> None:
        start = self.run_hook("session-start", {"extra": {"turn_id": "t5"}})
        end = self.run_hook("session-end", {"extra": {"turn_id": "t6"}})
        self.assertEqual(start.returncode, 0, start.stderr)
        self.assertEqual(end.returncode, 0, end.stderr)
        self.assertTrue((self.state / "plain-language-session-start.json").is_file())
        self.assertTrue((self.state / "plain-language-session-end.json").is_file())


if __name__ == "__main__":
    unittest.main()
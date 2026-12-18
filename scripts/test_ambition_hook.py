#!/usr/bin/env python3
"""Tests for the ambient ambition hook: injection, dedupe, shadow, fail-open."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "hooks" / "ambition_hook.py"


def load_hook():
    spec = importlib.util.spec_from_file_location("ambition_hook", HOOK)
    if spec is None or spec.loader is None:
        raise AssertionError(f"cannot load {HOOK}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class AmbitionHookTests(unittest.TestCase):
    def setUp(self) -> None:
        self.hook = load_hook()
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.state = Path(self.temp.name) / "state.json"
        self.shadow_log = Path(self.temp.name) / "shadow.jsonl"
        self._old_state = os.environ.get("AMBITIOUS_HOOK_STATE")
        self._old_shadow = os.environ.get("AMBITIOUS_HOOK_SHADOW_LOG")
        os.environ["AMBITIOUS_HOOK_STATE"] = str(self.state)
        os.environ["AMBITIOUS_HOOK_SHADOW_LOG"] = str(self.shadow_log)

    def tearDown(self) -> None:
        if self._old_state is None:
            os.environ.pop("AMBITIOUS_HOOK_STATE", None)
        else:
            os.environ["AMBITIOUS_HOOK_STATE"] = self._old_state
        if self._old_shadow is None:
            os.environ.pop("AMBITIOUS_HOOK_SHADOW_LOG", None)
        else:
            os.environ["AMBITIOUS_HOOK_SHADOW_LOG"] = self._old_shadow

    def _run_json(self, data: dict) -> str:
        output = io.StringIO()
        old_stdin = sys.stdin
        sys.stdin = io.StringIO(json.dumps(data))
        try:
            with contextlib.redirect_stdout(output):
                self.hook.main()
        finally:
            sys.stdin = old_stdin
        return output.getvalue()

    def test_injects_contract_on_user_turn(self) -> None:
        output = self._run_json(
            {
                "extra": {
                    "turn_id": "amb-1",
                    "user_message": "Make this 100x faster.",
                }
            }
        )
        self.assertIn("AMBIENT AMBITION", output)
        self.assertIn("10x outcome", output)

    def test_same_turn_is_deduplicated(self) -> None:
        data = {
            "extra": {
                "turn_id": "amb-2",
                "user_message": "Delete half the codebase without breaking anything.",
            }
        }
        self.assertTrue(self._run_json(data))
        self.assertEqual(self._run_json(data), "")

    def test_empty_message_injects_nothing(self) -> None:
        output = self._run_json(
            {"extra": {"turn_id": "amb-3", "user_message": ""}}
        )
        self.assertEqual(output, "")

    def test_shadow_logs_and_emits_nothing(self) -> None:
        os.environ["AMBITIOUS_HOOK_SHADOW"] = "1"
        try:
            output = self._run_json(
                {
                    "extra": {
                        "turn_id": "amb-4",
                        "user_message": "Cut onboarding from days to minutes.",
                    }
                }
            )
        finally:
            os.environ.pop("AMBITIOUS_HOOK_SHADOW", None)
        self.assertEqual(output, "")
        self.assertTrue(self.shadow_log.exists())
        lines = self.shadow_log.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 1)
        self.assertEqual(json.loads(lines[0])["turn_id"], "amb-4")

    def test_malformed_json_fails_open(self) -> None:
        output = io.StringIO()
        old_stdin = sys.stdin
        sys.stdin = io.StringIO("{not json")
        try:
            with contextlib.redirect_stdout(output):
                self.hook.main()
        finally:
            sys.stdin = old_stdin
        self.assertEqual(output.getvalue(), "")

    def test_cli_shadow_emits_nothing(self) -> None:
        env = os.environ.copy()
        env["AMBITIOUS_HOOK_SHADOW"] = "1"
        env["AMBITIOUS_HOOK_SHADOW_LOG"] = str(self.shadow_log)
        result = subprocess.run(
            [sys.executable, str(HOOK), "--shadow"],
            input=json.dumps(
                {"extra": {"turn_id": "amb-5", "user_message": "Prove the invariants."}}
            ),
            text=True,
            capture_output=True,
            env=env,
            check=False,
        )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertTrue(self.shadow_log.exists())


if __name__ == "__main__":
    unittest.main()
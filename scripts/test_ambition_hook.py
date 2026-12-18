#!/usr/bin/env python3
"""Tests for the ambition hook: ambient reminder, brief mode, dedupe, shadow, fail-open."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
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

    def _run_stdin(self, text: str) -> str:
        output = io.StringIO()
        old_stdin = sys.stdin
        sys.stdin = io.StringIO(text)
        try:
            with contextlib.redirect_stdout(output):
                self.hook.main()
        finally:
            sys.stdin = old_stdin
        return output.getvalue()

    def _run_json(self, data: dict) -> str:
        return self._run_stdin(json.dumps(data))

    def _run_json_args(self, data: dict, args: list[str]) -> str:
        old_argv = sys.argv
        sys.argv = ["ambition_hook.py", *args]
        try:
            return self._run_json(data)
        finally:
            sys.argv = old_argv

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

    def test_recent_turn_survives_trim(self) -> None:
        self.state.write_text(
            json.dumps({"turns": [f"z-{index}" for index in range(500)]}),
            encoding="utf-8",
        )
        data = {
            "extra": {
                "turn_id": "a-new-turn",
                "user_message": "Cut onboarding from days to minutes.",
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
        self.assertEqual(self._run_stdin("{not json"), "")

    def test_brief_emits_on_research_complete_marker(self) -> None:
        output = self._run_json_args(
            {
                "extra": {
                    "turn_id": "brief-1",
                    "user_message": "Research complete. [[research-complete]] Plan the migration.",
                }
            },
            ["--brief"],
        )
        self.assertIn("AMBITIOUS BRIEF", output)
        self.assertIn("Preserve all original constraints", output)

    def test_brief_requires_marker(self) -> None:
        output = self._run_json_args(
            {
                "extra": {
                    "turn_id": "brief-2",
                    "user_message": "Plan the migration.",
                }
            },
            ["--brief"],
        )
        self.assertEqual(output, "")

    def test_brief_deduplicates_per_turn(self) -> None:
        data = {
            "extra": {
                "turn_id": "brief-3",
                "user_message": "Research complete. [[brief]] Plan the migration.",
            }
        }
        self.assertTrue(self._run_json_args(data, ["--brief"]))
        self.assertEqual(self._run_json_args(data, ["--brief"]), "")

    def test_shadow_wins_over_brief(self) -> None:
        os.environ["AMBITIOUS_HOOK_SHADOW"] = "1"
        try:
            output = self._run_json_args(
                {
                    "extra": {
                        "turn_id": "brief-4",
                        "user_message": "Research complete. [[brief]] Plan the migration.",
                    }
                },
                ["--brief"],
            )
        finally:
            os.environ.pop("AMBITIOUS_HOOK_SHADOW", None)
        self.assertEqual(output, "")
        self.assertTrue(self.shadow_log.exists())

    def test_reframe_emits_without_marker(self) -> None:
        output = self._run_json_args(
            {
                "extra": {
                    "turn_id": "reframe-1",
                    "user_message": "Fix the hook so it reframes automatically.",
                }
            },
            ["--reframe"],
        )
        self.assertIn("AMBITIOUS REFRAME", output)
        self.assertIn("domain-specific terms", output)

    def test_reframe_deduplicates_per_turn(self) -> None:
        data = {
            "extra": {
                "turn_id": "reframe-2",
                "user_message": "Reframe this automatically.",
            }
        }
        self.assertTrue(self._run_json_args(data, ["--reframe"]))
        self.assertEqual(self._run_json_args(data, ["--reframe"]), "")


if __name__ == "__main__":
    unittest.main()
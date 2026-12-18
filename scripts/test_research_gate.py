#!/usr/bin/env python3
"""Tests for the research gate trial: eval cases and hook trigger/dedupe."""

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


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise AssertionError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ResearchEvalTests(unittest.TestCase):
    def setUp(self) -> None:
        self.eval = load_module("research_eval", ROOT / "scripts" / "research_eval.py")

    def test_six_cases_with_expected_research(self) -> None:
        cases = self.eval.CASES
        self.assertEqual(len(cases), 6)
        self.assertEqual(len({case["id"] for case in cases}), 6)
        self.assertEqual(sum(bool(case["expected_research"]) for case in cases), 3)
        for case in cases:
            self.assertTrue(case["prompt"])
            self.assertTrue(case["why"])

    def test_expected_mix_is_not_all_or_none(self) -> None:
        research = [case for case in self.eval.CASES if case["expected_research"]]
        no_research = [case for case in self.eval.CASES if not case["expected_research"]]
        self.assertEqual(len(research), 3)
        self.assertEqual(len(no_research), 3)


class ResearchGateHookTests(unittest.TestCase):
    def setUp(self) -> None:
        self.hook = load_module("research_gate_hook", ROOT / "hooks" / "research_gate_hook.py")
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.state = Path(self.temp.name) / "state.json"
        self._old_state = os.environ.get("RESEARCH_GATE_STATE")
        os.environ["RESEARCH_GATE_STATE"] = str(self.state)

    def tearDown(self) -> None:
        if self._old_state is None:
            os.environ.pop("RESEARCH_GATE_STATE", None)
        else:
            os.environ["RESEARCH_GATE_STATE"] = self._old_state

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

    def test_trigger_injects_contract(self) -> None:
        output = self._run_json(
            {
                "extra": {
                    "turn_id": "t1",
                    "user_message": "What is the current PyYAML safe_load API?",
                    "is_first_turn": True,
                }
            }
        )
        self.assertIn("RESEARCH GATE", output)
        self.assertIn("Research: needed | not needed", output)

    def test_no_trigger_injects_nothing(self) -> None:
        output = self._run_json(
            {
                "extra": {
                    "turn_id": "t2",
                    "user_message": "Refactor the local helper to reduce duplication.",
                    "is_first_turn": True,
                }
            }
        )
        self.assertEqual(output, "")

    def test_same_turn_is_deduplicated(self) -> None:
        data = {
            "extra": {
                "turn_id": "t3",
                "user_message": "What is the current PyYAML safe_load API?",
                "is_first_turn": True,
            }
        }
        self.assertTrue(self._run_json(data))
        self.assertEqual(self._run_json(data), "")


if __name__ == "__main__":
    unittest.main()
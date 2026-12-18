import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "profile_hooks.py"
SPEC = importlib.util.spec_from_file_location("profile_hooks", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ProfileHookTests(unittest.TestCase):
    def test_merge_dedupes_and_preserves_existing(self) -> None:
        source = {"approvals": [
            {"event": "pre_llm_call", "command": "a"},
            {"event": "post_tool_call", "command": "b"},
        ]}
        target = {"approvals": [{"event": "pre_llm_call", "command": "a"}]}
        added = MODULE.merge_allowlist_entries(source, target)
        self.assertEqual(added, 1)
        self.assertEqual(len(target["approvals"]), 2)
        self.assertEqual(target["approvals"][0]["command"], "a")

    def test_merge_empty_source(self) -> None:
        target = {"approvals": [{"event": "pre_llm_call", "command": "a"}]}
        self.assertEqual(MODULE.merge_allowlist_entries({"approvals": []}, target), 0)
        self.assertEqual(len(target["approvals"]), 1)

    def test_rejects_unsafe_profile_name(self) -> None:
        with self.assertRaises(ValueError):
            MODULE.validate_profile("../../etc/passwd")
        with self.assertRaises(ValueError):
            MODULE.validate_profile("--help")

    def test_rejects_unknown_profile(self) -> None:
        with self.assertRaises(ValueError):
            MODULE.profile_command("unknown")


if __name__ == "__main__":
    unittest.main()
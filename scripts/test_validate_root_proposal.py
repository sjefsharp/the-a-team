#!/usr/bin/env python3
"""Tests for root proposal validation."""

from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path

from validate_root_proposal import validate


ORIGINAL = """---
id: root
scope: repository
owner: factory-owner
status: active
---

# Test

## Normative rules

### ROOT-001 — Test rule
- **Action:** The agent MUST test.
- **Verification:** Run the test.
- **Enforcement:** deterministic.
"""


class RootProposalTests(unittest.TestCase):
    def write(self, original: str, proposed_text: str) -> Path:
        tmp = tempfile.mkdtemp(dir=Path(__file__).resolve().parents[1])
        (Path(tmp) / "AGENTS.md").write_text(original, encoding="utf-8")
        proposed = Path(tmp) / "proposed.md"
        proposed.write_text(proposed_text, encoding="utf-8")
        self.addCleanup(shutil.rmtree, tmp)
        self.tmp = tmp
        return proposed

    def test_accepts_same_rules_within_cap(self) -> None:
        proposed = self.write(ORIGINAL, ORIGINAL + "\nExtra context.\n")
        result = validate(Path(self.tmp), proposed)
        self.assertTrue(result["ok"], result["errors"])

    def test_accepts_hyphenated_rule_ids(self) -> None:
        original = ORIGINAL.replace("ROOT-001 — Test rule", "ROOT-SEC-001 — Test rule")
        proposed = self.write(original, original + "\nExtra context.\n")
        result = validate(Path(self.tmp), proposed)
        self.assertTrue(result["ok"], result["errors"])

    def test_rejects_dropped_rule_action(self) -> None:
        broken = ORIGINAL.replace("- **Action:** The agent MUST test.\n", "")
        proposed = self.write(ORIGINAL, broken)
        result = validate(Path(self.tmp), proposed)
        self.assertFalse(result["ok"])
        self.assertTrue(any("Action count dropped" in error for error in result["errors"]))

    def test_rejects_empty_frontmatter_value(self) -> None:
        broken = ORIGINAL.replace("owner: factory-owner\n", "owner: \n")
        proposed = self.write(ORIGINAL, broken)
        result = validate(Path(self.tmp), proposed)
        self.assertFalse(result["ok"])
        self.assertTrue(any("frontmatter missing nonempty owner" in error for error in result["errors"]))

    def test_rejects_rule_labels_after_higher_heading(self) -> None:
        broken = ORIGINAL.replace("- **Action:** The agent MUST test.\n", "")
        broken = broken + "\n## Later\n\n- **Action:** Fake\n"
        proposed = self.write(ORIGINAL, broken)
        result = validate(Path(self.tmp), proposed)
        self.assertFalse(result["ok"])
        self.assertTrue(any("Action count dropped" in error for error in result["errors"]))

    def test_rejects_over_cap(self) -> None:
        proposed = self.write(ORIGINAL, ORIGINAL + "\n" + "\n".join(f"x{i}" for i in range(100)) + "\n")
        result = validate(Path(self.tmp), proposed)
        self.assertFalse(result["ok"])
        self.assertTrue(any("cap is 100" in error for error in result["errors"]))


if __name__ == "__main__":
    unittest.main()
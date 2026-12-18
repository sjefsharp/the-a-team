#!/usr/bin/env python3
"""Tests for the AGENTS.md hierarchy and agent-context checks."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CHECKER = REPO / "scripts/check_agents_md.py"


def write_repo(root: Path) -> None:
    (root / "docs/factory").mkdir(parents=True)
    (root / "docs/agents/contexts").mkdir(parents=True)
    (root / "docs/domain").mkdir(parents=True)
    (root / "AGENTS.md").write_text(
        """---
id: root
scope: repository
owner: factory-owner
status: active
---

# AGENTS.md — test

## Contexts
| Context | Agent card |
|---|---|
| test | [test](/docs/agents/contexts/test.md) |

## Read next
| If you are… | Read |
|---|---|
| Any task | `/docs/agents/README.md` |

## Normative rules
### ROOT-001 — Test rule
- **Action:** The agent MUST run the test.
- **Verification:** `make test-agents-md`.
- **Enforcement:** deterministic.
""",
        encoding="utf-8",
    )
    (root / "docs/factory/agents-map.md").write_text(
        "| /AGENTS.md | repository | test | factory-owner | active |\n",
        encoding="utf-8",
    )
    (root / "docs/agents/README.md").write_text(
        """# Agent contexts

## Current contexts
| Context | Card |
|---|---|
| test | [test](contexts/test.md) |
""",
        encoding="utf-8",
    )
    (root / "docs/agents/contexts/test.md").write_text("# test\n", encoding="utf-8")
    (root / "docs/agents/contexts/_template.md").write_text("# template\n", encoding="utf-8")
    (root / "docs/domain/context-map.md").write_text("### test\n", encoding="utf-8")


def run_check(root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CHECKER), "--repo", str(root)],
        text=True,
        capture_output=True,
    )


class AgentsDocsTests(unittest.TestCase):
    def test_valid_context_package_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_repo(root)
            result = run_check(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_root_line_cap_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_repo(root)
            with (root / "AGENTS.md").open("a", encoding="utf-8") as handle:
                handle.write("\n".join(f"x{i}" for i in range(100)) + "\n")
            result = run_check(root)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("exceeds limit 100", result.stdout)

    def test_missing_context_card_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_repo(root)
            (root / "docs/agents/contexts/test.md").unlink()
            result = run_check(root)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("broken link", result.stdout)

    def test_root_table_missing_card_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_repo(root)
            text = (root / "AGENTS.md").read_text(encoding="utf-8")
            (root / "AGENTS.md").write_text(
                text.replace("| test | [test](/docs/agents/contexts/test.md) |", "| test | |"),
                encoding="utf-8",
            )
            result = run_check(root)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("context card not in root table", result.stdout)

    def test_context_map_requires_card_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_repo(root)
            (root / "docs/domain/context-map.md").write_text("### other\n", encoding="utf-8")
            result = run_check(root)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("has no agent card", result.stdout)


if __name__ == "__main__":
    unittest.main()
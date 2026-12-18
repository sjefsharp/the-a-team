#!/usr/bin/env python3
"""Tests for the free/OSS/free-to-use software policy gate."""

from __future__ import annotations

import copy
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

import yaml

SCRIPT = Path(__file__).with_name("check_software_policy.py")


def write_repo(root: Path, items: list[dict], agents: list[dict]) -> None:
    docs = root / "docs/factory"
    docs.mkdir(parents=True)
    (docs / "software-inventory.yaml").write_text(
        yaml.safe_dump({"version": 1, "items": items}, sort_keys=False),
        encoding="utf-8",
    )
    (docs / "agent-provider-exceptions.yaml").write_text(
        yaml.safe_dump({"version": 1, "agents": agents}, sort_keys=False),
        encoding="utf-8",
    )


def run_policy(root: Path) -> tuple[int, str]:
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "--repo", str(root)],
        text=True,
        capture_output=True,
    )
    return proc.returncode, proc.stdout + proc.stderr


class SoftwarePolicyTests(unittest.TestCase):
    def base_items(self) -> list[dict]:
        return [
            {
                "id": "free-tool",
                "name": "Free Tool",
                "kind": "software",
                "license": "oss",
                "cost": "free",
                "status": "approved",
                "scope": "repository",
            },
            {
                "id": "chatgpt-provider",
                "name": "ChatGPT provider",
                "kind": "model-provider",
                "license": "proprietary",
                "cost": "paid",
                "status": "approved-exception",
                "scope": "per-agent",
                "approved_by": "user",
                "approved_on": date.today().isoformat(),
                "review_by": (date.today() + timedelta(days=30)).isoformat(),
            },
        ]

    def base_agents(self) -> list[dict]:
        return [
            {
                "agent": "my-agent",
                "provider": "chatgpt",
                "inventory_ref": "chatgpt-provider",
                "approved_by": "user",
                "approved_on": date.today().isoformat(),
                "cost_cap": "documented monthly cap",
                "review_by": (date.today() + timedelta(days=30)).isoformat(),
            }
        ]

    def test_free_and_approved_chatgpt_exception_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_repo(root, self.base_items(), self.base_agents())
            code, output = run_policy(root)
            self.assertEqual(code, 0, output)

    def test_paid_item_without_exception_fails(self) -> None:
        items = self.base_items()
        items[1]["status"] = "approved"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_repo(root, items, self.base_agents())
            code, output = run_policy(root)
            self.assertEqual(code, 1)
            self.assertIn("needs status 'approved-exception'", output)

    def test_paid_inventory_without_ledger_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_repo(root, self.base_items(), [])
            code, output = run_policy(root)
            self.assertEqual(code, 1)
            self.assertIn("has no named-agent ledger entry", output)

    def test_paid_ledger_missing_cost_cap_fails(self) -> None:
        agents = self.base_agents()
        agents[0].pop("cost_cap")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_repo(root, self.base_items(), agents)
            code, output = run_policy(root)
            self.assertEqual(code, 1)
            self.assertIn("needs cost_cap", output)

    def test_global_paid_agent_fails(self) -> None:
        agents = self.base_agents()
        agents[0]["agent"] = "default"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_repo(root, self.base_items(), agents)
            code, output = run_policy(root)
            self.assertEqual(code, 1)
            self.assertIn("must be a named agent", output)

    def test_expired_review_fails(self) -> None:
        agents = self.base_agents()
        agents[0]["review_by"] = (date.today() - timedelta(days=1)).isoformat()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_repo(root, self.base_items(), agents)
            code, output = run_policy(root)
            self.assertEqual(code, 1)
            self.assertIn("future review_by", output)

    def test_free_proprietary_license_fails(self) -> None:
        items = self.base_items()
        items[0]["license"] = "proprietary"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_repo(root, items, self.base_agents())
            code, output = run_policy(root)
            self.assertEqual(code, 1)
            self.assertIn("must be oss or free-to-use", output)


if __name__ == "__main__":
    unittest.main()
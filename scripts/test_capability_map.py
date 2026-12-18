#!/usr/bin/env python3
"""Tests for the capability registry and proposal tool."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import cast

import yaml

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import capability_map  # noqa: E402


VALID_REGISTRY = {
    "version": 1,
    "autonomy": "T0",
    "owner": "factory-owner",
    "last_scan": "2026-12-16",
    "next_review": "2026-12-24",
    "profiles": [{"name": "swe", "role": "implementation", "status": "present"}],
    "skills": [{"name": "ddd-modeling", "status": "present"}],
    "hooks": [{"name": "capability_hook.py", "status": "present"}],
    "capabilities": [
        {
            "id": "software-engineering",
            "name": "Software engineering",
            "status": "covered",
            "demand": ["implementation tasks"],
            "assets": ["profile:swe", "skill:ddd-modeling"],
            "gap_type": "none",
            "minimal_fix": "none",
            "owner": "swe",
        },
        {
            "id": "web-pilot",
            "name": "Web pilot",
            "status": "future",
            "demand": ["web use case"],
            "assets": [],
            "gap_type": "none",
            "minimal_fix": "product brief, template/version, web tooling",
            "owner": "factory-owner",
        },
    ],
    "gaps": [],
    "decisions": [],
}
TERMS = cast(list[dict], VALID_REGISTRY["capabilities"])
CAPABILITIES = TERMS


class CapabilityMapTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.repo = Path(self.temp.name)
        self.factory = self.repo / "docs" / "factory"
        self.factory.mkdir(parents=True)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write_registry(self, data: dict) -> None:
        (self.factory / "capability-map.yaml").write_text(
            yaml.safe_dump(data, sort_keys=False),
            encoding="utf-8",
        )

    def write_generated(self, data: dict) -> None:
        (self.factory / "capability-map.md").write_text(
            capability_map.generate_markdown(data),
            encoding="utf-8",
        )

    def test_valid_registry(self) -> None:
        self.write_registry(VALID_REGISTRY)
        self.write_generated(VALID_REGISTRY)
        self.assertEqual(capability_map.validate(self.repo), [])

    def test_duplicate_capability_id(self) -> None:
        data = {
            **VALID_REGISTRY,
            "capabilities": [
                CAPABILITIES[0],
                {**CAPABILITIES[0], "name": "Another name"},
            ],
        }
        self.write_registry(data)
        self.write_generated(data)
        errors, _ = capability_map.scan(self.repo)
        flat = " ".join(" ".join(error.get("errors", [])) for error in errors)
        self.assertTrue(any("duplicate capability id" in error.get("id", "") for error in errors) or "duplicate capability id" in flat)

    def test_missing_owner(self) -> None:
        data = {**VALID_REGISTRY, "capabilities": [{**CAPABILITIES[0], "owner": ""}]}
        self.write_registry(data)
        self.write_generated(data)
        errors, _ = capability_map.scan(self.repo)
        flat = " ".join(" ".join(error.get("errors", [])) for error in errors)
        self.assertTrue(any("missing owner" in error.get("id", "") for error in errors) or "missing owner" in flat)

    def test_invalid_asset_prefix(self) -> None:
        data = {**VALID_REGISTRY, "capabilities": [{**CAPABILITIES[0], "assets": ["swe"]}]}
        self.write_registry(data)
        self.write_generated(data)
        errors, _ = capability_map.scan(self.repo)
        flat = " ".join(" ".join(error.get("errors", [])) for error in errors)
        self.assertTrue(any("invalid asset prefix" in error.get("id", "") for error in errors) or "invalid asset prefix" in flat)

    def test_generate_writes_markdown(self) -> None:
        self.write_registry(VALID_REGISTRY)
        self.assertEqual(capability_map.generate(self.repo), 0)
        output = (self.factory / "capability-map.md").read_text(encoding="utf-8")
        self.assertIn("# Capability Map", output)
        self.assertIn("Software engineering", output)

    def test_propose_web_is_not_allowed_under_t0(self) -> None:
        self.write_registry(VALID_REGISTRY)
        self.write_generated(VALID_REGISTRY)
        proposal = capability_map.propose(self.repo, "add a web deployment bot")
        self.assertEqual(proposal["status"], "proposed")
        self.assertEqual(proposal["capability"], "web-pilot")
        self.assertFalse(proposal["creation_allowed"])
        self.assertEqual(proposal["autonomy"], "T0")

    def test_register_dry_run(self) -> None:
        self.write_registry(VALID_REGISTRY)
        self.write_generated(VALID_REGISTRY)
        proposal = capability_map.propose(self.repo, "add a web deployment bot")
        proposal_path = self.repo / "proposal.json"
        proposal_path.write_text(json.dumps(proposal), encoding="utf-8")
        result = capability_map.register(self.repo, str(proposal_path), apply=False, approved_by="test")
        self.assertEqual(result, 0)
        data = yaml.safe_load((self.factory / "capability-map.yaml").read_text(encoding="utf-8"))
        self.assertEqual(len(data["decisions"]), 0)

    def test_register_apply(self) -> None:
        self.write_registry(VALID_REGISTRY)
        self.write_generated(VALID_REGISTRY)
        proposal = capability_map.propose(self.repo, "add a web deployment bot")
        proposal_path = self.repo / "proposal.json"
        proposal_path.write_text(json.dumps(proposal), encoding="utf-8")
        result = capability_map.register(self.repo, str(proposal_path), apply=True, approved_by="test")
        self.assertEqual(result, 0)
        data = yaml.safe_load((self.factory / "capability-map.yaml").read_text(encoding="utf-8"))
        self.assertEqual(len(data["decisions"]), 1)
        self.assertEqual(data["decisions"][0]["approved_by"], "test")
        self.assertTrue(list(self.factory.glob("capability-map.yaml.bak-*")))

    def test_propose_output_outside_repo_rejected(self) -> None:
        self.write_registry(VALID_REGISTRY)
        outside = self.repo.parent / "proposal.json"
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "capability_map.py"),
                "propose",
                "--repo",
                str(self.repo),
                "--demand",
                "add a web deployment bot",
                "--out",
                str(outside),
            ],
            text=True,
            capture_output=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("--out must be inside", result.stderr)
        self.assertFalse(outside.exists())


if __name__ == "__main__":
    unittest.main()
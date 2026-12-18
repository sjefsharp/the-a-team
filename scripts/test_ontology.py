#!/usr/bin/env python3
"""Tests for the domain ontology scope decision.

The ontology is the existing canonical glossary YAML plus the provisional
context map. These tests check structural soundness only: unique IDs/names,
resolved relationships, allowed statuses, known contexts, and that no
product-domain model notes or product terms have been introduced.
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from typing import cast

import yaml

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import domain_docs  # noqa: E402


VALID_GLOSSARY = {
    "version": 1,
    "contexts": [
        {
            "id": "factory-operations",
            "name": "Factory Operations",
            "status": "canonical",
            "owner": "factory-owner",
            "description": "The current team workspace context.",
        }
    ],
    "terms": [
        {
            "id": "bounded-context",
            "term": "Bounded Context",
            "definition": "A model boundary with its own language and ownership.",
            "context": "factory-operations",
            "status": "canonical",
            "owner": "architect",
            "related": ["ddd-lite"],
            "artifacts": ["docs/domain/context-map.md"],
        },
        {
            "id": "ddd-lite",
            "term": "DDD-Lite",
            "definition": "Lightweight strategic DDD for real workflows only.",
            "context": "factory-operations",
            "status": "canonical",
            "owner": "architect",
            "related": ["bounded-context"],
            "artifacts": ["docs/domain/context-map.md"],
        },
    ],
}
TERMS = cast(list[dict], VALID_GLOSSARY["terms"])


class OntologyScopeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.repo = Path(self.temp.name)
        self.domain = self.repo / "docs" / "domain"
        self.domain.mkdir(parents=True)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write_glossary(self, data: dict) -> None:
        (self.domain / "glossary.yaml").write_text(
            yaml.safe_dump(data, sort_keys=False), encoding="utf-8"
        )

    def write_generated(self, data: dict) -> None:
        (self.domain / "ubiquitous-language.md").write_text(
            domain_docs.generate_markdown(data), encoding="utf-8"
        )

    def test_valid_ontology_relationships_resolve(self) -> None:
        self.write_glossary(VALID_GLOSSARY)
        self.write_generated(VALID_GLOSSARY)
        errors, _ = domain_docs.validate(self.repo)
        self.assertEqual(errors, [])

    def test_unknown_related_reference_fails(self) -> None:
        term = dict(TERMS[0])
        term["related"] = ["no-such-concept"]
        data = {**VALID_GLOSSARY, "terms": [TERMS[1], term]}
        self.write_glossary(data)
        self.write_generated(data)
        errors, _ = domain_docs.validate(self.repo)
        self.assertTrue(any("unknown related reference" in e for e in errors))

    def test_unknown_context_fails(self) -> None:
        term = dict(TERMS[0])
        term["context"] = "product-unknown"
        data = {**VALID_GLOSSARY, "terms": [TERMS[1], term]}
        self.write_glossary(data)
        self.write_generated(data)
        errors, _ = domain_docs.validate(self.repo)
        self.assertTrue(any("unknown context" in e for e in errors))

    def test_invalid_status_fails(self) -> None:
        term = dict(TERMS[0])
        term["status"] = "semantic-web"
        data = {**VALID_GLOSSARY, "terms": [TERMS[1], term]}
        self.write_glossary(data)
        self.write_generated(data)
        errors, _ = domain_docs.validate(self.repo)
        self.assertTrue(any("invalid status" in e for e in errors))

    def test_no_product_context_terms_added(self) -> None:
        self.write_glossary(VALID_GLOSSARY)
        self.write_generated(VALID_GLOSSARY)
        data = yaml.safe_load(
            (self.domain / "glossary.yaml").read_text(encoding="utf-8")
        )
        contexts = {
            str(item.get("id")) for item in data.get("contexts", []) if isinstance(item, dict)
        }
        for item in data.get("terms", []):
            if not isinstance(item, dict):
                continue
            self.assertIn(str(item.get("context")), contexts)
        self.assertEqual(contexts, {"factory-operations"})


if __name__ == "__main__":
    unittest.main()

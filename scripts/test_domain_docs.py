#!/usr/bin/env python3
"""Tests for the domain register validator and generator."""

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
            "related": [],
            "artifacts": ["docs/domain/context-map.md"],
        }
    ],
}
TERMS = cast(list[dict], VALID_GLOSSARY["terms"])


class DomainDocsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.repo = Path(self.temp.name)
        self.domain = self.repo / "docs" / "domain"
        self.domain.mkdir(parents=True)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write_glossary(self, data: dict) -> None:
        (self.domain / "glossary.yaml").write_text(
            yaml.safe_dump(data, sort_keys=False),
            encoding="utf-8",
        )

    def write_generated(self, data: dict) -> None:
        (self.domain / "ubiquitous-language.md").write_text(
            domain_docs.generate_markdown(data),
            encoding="utf-8",
        )

    def test_valid_register(self) -> None:
        self.write_glossary(VALID_GLOSSARY)
        self.write_generated(VALID_GLOSSARY)
        errors, _ = domain_docs.validate(self.repo)
        self.assertEqual(errors, [])

    def test_duplicate_term_id(self) -> None:
        data = {
            **VALID_GLOSSARY,
            "terms": [
                TERMS[0],
                {**TERMS[0], "term": "Another Name"},
            ],
        }
        self.write_glossary(data)
        (self.domain / "ubiquitous-language.md").write_text("# generated\n", encoding="utf-8")
        errors, _ = domain_docs.validate(self.repo)
        self.assertTrue(any("duplicate term id" in error for error in errors))

    def test_missing_definition(self) -> None:
        term = dict(TERMS[0])
        term.pop("definition")
        data = {**VALID_GLOSSARY, "terms": [term]}
        self.write_glossary(data)
        self.write_generated(data)
        errors, _ = domain_docs.validate(self.repo)
        self.assertTrue(any("missing definition" in error for error in errors))

    def test_unknown_context(self) -> None:
        term = dict(TERMS[0])
        term["context"] = "product-unknown"
        data = {**VALID_GLOSSARY, "terms": [term]}
        self.write_glossary(data)
        self.write_generated(data)
        errors, _ = domain_docs.validate(self.repo)
        self.assertTrue(any("unknown context" in error for error in errors))

    def test_stale_generated_file(self) -> None:
        self.write_glossary(VALID_GLOSSARY)
        (self.domain / "ubiquitous-language.md").write_text("# stale\n", encoding="utf-8")
        errors, _ = domain_docs.validate(self.repo)
        self.assertTrue(any("stale" in error for error in errors))

    def test_generate_writes_file(self) -> None:
        self.write_glossary(VALID_GLOSSARY)
        self.assertEqual(domain_docs.generate(self.repo), 0)
        output = (self.domain / "ubiquitous-language.md").read_text(encoding="utf-8")
        self.assertIn("# Ubiquitous Language", output)
        self.assertIn("### Bounded Context", output)


if __name__ == "__main__":
    unittest.main()
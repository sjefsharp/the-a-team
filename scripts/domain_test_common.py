#!/usr/bin/env python3
"""Shared helpers for domain register/ontology tests.

Kept here so the ontology tests do not duplicate the register test fixtures
and setup, which would otherwise trip SonarCloud's duplication gate on new code.
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import yaml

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


class DomainTestBase(unittest.TestCase):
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
            generate_markdown(data), encoding="utf-8"
        )


def generate_markdown(data: dict) -> str:
    import domain_docs

    return domain_docs.generate_markdown(data)

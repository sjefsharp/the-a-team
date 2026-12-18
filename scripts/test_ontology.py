#!/usr/bin/env python3
"""Tests for the domain ontology scope decision.

The ontology is the existing canonical glossary YAML plus the provisional
context map. These tests check structural soundness only: unique IDs/names,
resolved relationships, allowed statuses, known contexts, and that no
product-domain model notes or product terms have been introduced.
"""

from __future__ import annotations

import unittest
from pathlib import Path
from typing import cast

import domain_test_common as common  # noqa: E402
import domain_docs  # noqa: E402
import yaml

VALID_GLOSSARY = common.VALID_GLOSSARY
TERMS = cast(list[dict], VALID_GLOSSARY["terms"])


class OntologyScopeTests(common.DomainTestBase):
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
            str(item.get("id"))
            for item in data.get("contexts", [])
            if isinstance(item, dict)
        }
        for item in data.get("terms", []):
            if not isinstance(item, dict):
                continue
            self.assertIn(str(item.get("context")), contexts)
        self.assertEqual(contexts, {"factory-operations"})

    @unittest.skipUnless(
        (Path(__file__).resolve().parents[1] / "docs" / "domain" / "glossary.yaml").exists(),
        "requires the repository glossary",
    )
    def test_actual_repository_scope_factory_operations_only(self) -> None:
        repo = Path(__file__).resolve().parents[1]
        data = yaml.safe_load(
            (repo / "docs" / "domain" / "glossary.yaml").read_text(encoding="utf-8")
        )
        contexts = {
            str(item.get("id"))
            for item in data.get("contexts", [])
            if isinstance(item, dict)
        }
        self.assertEqual(contexts, {"factory-operations"})
        for item in data.get("terms", []):
            if not isinstance(item, dict):
                continue
            self.assertEqual(str(item.get("context")), "factory-operations")


if __name__ == "__main__":
    unittest.main()

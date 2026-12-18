#!/usr/bin/env python3
"""Tests for the domain register validator and generator."""

from __future__ import annotations

from pathlib import Path
from typing import cast

import domain_test_common as common  # noqa: E402
import domain_docs  # noqa: E402

VALID_GLOSSARY = common.VALID_GLOSSARY
TERMS = cast(list[dict], VALID_GLOSSARY["terms"])


class DomainDocsTests(common.DomainTestBase):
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
    import unittest

    unittest.main()

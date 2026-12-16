# Domain and Ubiquitous Language

This repository is a workspace for the team and for future products. It is not a product repository yet. The DDD setup is intentionally small: one current bounded context, a provisional context map, and a canonical term register. Product contexts and product terms wait for a real use case.

## Scope

- **Current context:** `factory-operations` covers the team workspace: intake, discovery/design, scaffold/generate, build/test/validate, release/operate, and factory improvement.
- **Future contexts:** one product context per product when a use case and domain owner exist. Do not define product terms now.
- **Web use case:** deferred. No web product brief, model, or terms are part of this setup.
- **Source of truth:** `docs/domain/glossary.yaml` is canonical. `docs/domain/ubiquitous-language.md` is generated. Markdown for narrative and ADRs is canonical for decisions.
- **Factory terms:** `docs/factory/language.yaml` remains the factory/team term register. It is scoped differently from this domain register and is not a duplicate of it.

## DDD-lite approach

Use strategic DDD to choose boundaries and a small number of tactical patterns only where a real workflow needs them. Do not force aggregates, a full context map, or a complete model before discovery. Start with one discovery brief and one provisional context map. Add a model note only when a real workflow is selected.

## Canonical workflow

1. Update `docs/domain/glossary.yaml`.
2. Run `python3 scripts/domain_docs.py validate --repo .`.
3. Run `python3 scripts/domain_docs.py generate --repo .`.
4. Review the generated `docs/domain/ubiquitous-language.md` diff.
5. Run `make test-domain-docs`.
6. Include the glossary, generated file, ADR or review note, and affected artifacts in the same change set.

The validator checks unique term IDs and terms, required fields, known contexts, allowed statuses, and generated-file drift. It does not prove that a definition matches real usage. Human and architect review still check semantics.

## No wiki or RAG source of truth

Use the repository as canonical. A wiki is a human surface, not an authority. RAG is retrieval, not truth. Start with exact lookup, `rg`, and keyword search. Add a generated search index when the corpus grows. Add embeddings or RAG only when justified, and make retrieval citation-first: retrieve candidates, read the source, and let the source win.

## Open questions

- Who owns product domains later, and how does a product context get approved?
- Should factory operations stay one context, or split product intake from platform/factory delivery?
- Should the template catalog have its own context or stay inside factory operations?
- When the first real use case arrives, which one workflow gets the first model note?

## Commands

```sh
python3 scripts/domain_docs.py validate --repo .
python3 scripts/domain_docs.py generate --repo .
make test-domain-docs
```
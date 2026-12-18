---
status: accepted
owner: factory-owner
review: 2026-12-25
---

# ADR-0004: Domain ontology scope — reuse the canonical glossary as the ontology

## Context

Execution plan item 02 asks for an appropriate machine-interpretable ontology extending the DDD-lite foundation, Ubiquitous Language, bounded contexts, and canonical registers, without unnecessary semantic infrastructure. The workspace already has:

- `docs/domain/glossary.yaml`: canonical term register with term IDs, definitions, contexts, statuses, owners, aliases, related terms, examples, and artifacts.
- `docs/domain/ubiquitous-language.md`: generated from the glossary; must not be edited directly.
- `docs/domain/context-map.md`: provisional bounded-context relationship layer.
- `docs/factory/language.yaml`: separate factory/team term register, not a duplicate glossary.
- `scripts/domain_docs.py`: structural validator/generator with tests and CI.
- `docs/factory/capability-map.yaml`: capability coverage map; DDD/ubiquitous language is covered by existing skills and docs.

There is no separate ontology engine, triple store, typed fact graph, or product-domain model. Adding one now would be speculative semantic infrastructure and would invent product terms before a real use case.

## Decision

Adopt the existing canonical glossary as the machine-interpretable ontology for `factory-operations`:

1. Terms are ontology concepts. Each concept has a stable ID, canonical term, definition, context, status, owner, aliases, avoid guidance, examples, and artifacts.
2. `related` fields are the relationship layer between concepts within the same bounded context.
3. `docs/domain/context-map.md` is the bounded-context relationship layer (factory-operations to future product contexts).
4. `docs/factory/language.yaml` remains a separate factory/team register; it is not merged into the domain ontology.
5. No product-domain terms, product contexts, model notes, or web terms are added. Product contexts and terms wait for a real use case and domain owner.
6. No new schema engine or generated ontology file is added. The validator checks structure, unique IDs/names, allowed statuses, known contexts, and generated-file drift.

## Consequences

- The team gets a machine-interpretable ontology immediately, with validation and CI, without inventing a product domain.
- Structural validation is honest about its limits: it checks schema and drift, not whether definitions match real usage. Human and architect review still check semantics.
- Future product work can extend the ontology through a reviewable change set only when a product context is approved.
- The ontology scope is `factory-operations` only. Cross-context relationships require explicit mapping.

## Related

- `docs/domain/README.md`
- `docs/domain/discovery.md`
- `docs/domain/context-map.md`
- `docs/domain/glossary.yaml`
- `docs/domain/ubiquitous-language.md`
- `docs/factory/adr/0002-ddd-and-ubiquitous-language-scope.md`
- `docs/factory/language.yaml`
- `docs/factory/capability-map.yaml`
- `scripts/domain_docs.py`
- `scripts/test_domain_docs.py`
- `scripts/test_ontology.py`

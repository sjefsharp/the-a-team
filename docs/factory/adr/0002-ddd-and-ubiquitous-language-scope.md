# ADR-0002: DDD and Ubiquitous Language Scope

Status: accepted.

## Context

The-a-team is a monorepo workspace for the team and for future products. It is a software factory first, not a product repository. The team asked for DDD and ubiquitous language, but there is no real product use case yet. A full enterprise model or a large product glossary would invent domain knowledge.

## Decision

Use DDD-lite with one current bounded context, `factory-operations`, and a clear path to one product context per future product.

1. `docs/domain/glossary.yaml` is the canonical domain/ubiquitous language register.
2. `docs/domain/ubiquitous-language.md` is generated from that register. Do not edit it directly.
3. `docs/factory/language.yaml` remains the factory/team term register. It is scoped differently and is not a duplicate glossary.
4. `docs/domain/discovery.md` records the current workspace, actors, workflows, events, invariants, and open questions.
5. `docs/domain/context-map.md` is provisional. It includes `factory-operations` now and leaves room for future product contexts.
6. A product context and product terms are created only when a real use case and domain owner exist.
7. The web use case is deferred. No web product brief, model, or terms are part of this ADR.
8. The repository remains canonical. A wiki is a human surface, not a source of truth. RAG is retrieval, not truth. Start with exact lookup and keyword search; add a generated index or RAG only when justified and evaluated.

## Consequences

- The team gets a durable language and boundary foundation without inventing a product domain.
- Future product work can add contexts and terms through a reviewable change set.
- The factory can start with a real use case without pretending the product domain is already modeled.
- The setup needs semantic review. The validator checks structure and generated-file drift, not whether definitions match reality.

## Alternatives considered

- A full DDD model for every future product. Rejected: it would invent users, rules, and boundaries before evidence.
- A separate wiki or RAG as the source of truth. Rejected: it duplicates canonical content and weakens review.
- One global glossary for the team and every product. Rejected: it conflates factory operations with product-specific meanings.
- No DDD setup. Rejected: the workspace will grow, and language/boundaries should be explicit early enough to prevent silent drift.

## Related

- `docs/domain/README.md`
- `docs/domain/discovery.md`
- `docs/domain/context-map.md`
- `docs/domain/glossary.yaml`
- `docs/factory/adr/0001-monorepo-factory.md`
- `docs/factory/OPERATING-MODEL.md`
# Software Factory — Documentation

This repository is the source workspace for a software factory that produces digital products — websites, mobile apps, APIs/backend services, data/AI systems, integrations, and internal tools — depending on the use case.

## Scope

- In scope: first-party factory code, templates, product workspaces, schemas, docs, ADRs, factory language, and portfolio/operating records.
- Not in scope: build artifacts, secrets, production data, third-party assets, or external systems’ own repositories. Those have their own storage/access/lifecycle rules.
- The repository is a monorepo with independent product/deployable boundaries, not one universally deployed monolith.

## Status

Initial skeleton, approved by the human principal on 2026-12-16. No product code yet; pilot intake is blocked pending a real use case. The factory owner, operating model, ownership, ADR, and language seed are in place. A first product archetype and use case will be selected next.

## Authority / reading order

1. `CHARTER.md` — purpose, principles, lifecycle, non-goals.
2. `OWNERSHIP.md` — roles, decision rights, edit rights, high-risk rules, escalation.
4. `OPERATING-MODEL.md` — stages, gates, monorepo boundaries, template/release strategy.
5. `adr/0001-monorepo-factory.md` — the architectural decision and consequences.
6. `agents-map.md` and `agents-md-authoring.md` — AGENTS.md hierarchy and authoring/review rules.
7. `language.yaml` — factory-level terms.
8. `docs/products/` — product-spec and per-product language templates.

Do not treat generated docs as canonical; edit the source and regenerate.

## Non-goals

- A single universal app generator for every possible product.
- Building every platform archetype at once.
- A separate wiki or RAG as the source of truth.
- Autonomous high-risk actions (deploy, publish, spend, delete, production-data access, external communication) without human approval.
- Importing the old repository’s domain register as canonical.

## Next steps

1. Human/factory-owner review and approve this charter/ownership/ADR.
2. Select one product archetype and one real use case.
3. Create a product-spec card and pilot the factory path.
4. Add only the tooling/CI needed for that path.
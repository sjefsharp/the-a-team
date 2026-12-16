# Software Factory — Documentation

This repository is the source workspace for a software factory that produces digital products — websites, mobile apps, APIs/backend services, data/AI systems, integrations, and internal tools — depending on the use case.

## Scope

- In scope: first-party factory code, templates, product workspaces, schemas, docs, ADRs, factory language, and portfolio/operating records.
- Not in scope: build artifacts, secrets, production data, third-party assets, or external systems’ own repositories. Those have their own storage/access/lifecycle rules.
- The repository is a monorepo with independent product/deployable boundaries, not one universally deployed monolith.

## Status

Initial skeleton, approved by the human principal on 2026-12-16. No product code yet. A DDD-lite foundation is in place under `docs/domain/` for the team workspace and future product domains. Pilot intake is deferred pending a real use case; the web use case is intentionally later. The factory owner, operating model, ownership, ADR, and language seed are in place.

## Authority / reading order

1. `CHARTER.md` — purpose, principles, lifecycle, non-goals.
2. `OWNERSHIP.md` — roles, decision rights, edit rights, high-risk rules, escalation.
3. `OPERATING-MODEL.md` — stages, gates, monorepo boundaries, template/release strategy.
4. `adr/0001-monorepo-factory.md` — the architectural decision and consequences.
5. `../domain/README.md` — DDD-lite scope, discovery brief, provisional context map, and canonical term register.
6. `agents-map.md` and `agents-md-authoring.md` — AGENTS.md hierarchy and authoring/review rules.
7. `language.yaml` — factory-level terms.
8. `communication.md` — clear-language, AI-slop, and structured next-action defaults.
9. `docs/products/` — product-spec and per-product language templates.
10. `docs-manifest.json` and `skills/doc-drift-steward/SKILL.md` — read-only documentation-drift phase 1.

Do not treat generated docs as canonical; edit the source and regenerate.

## Documentation drift — phase 1

Phase 1 is read-only. `docs-manifest.json` maps documentation to sources/triggers; `scripts/doc_drift.py` scans git changes; hooks write reports to `~/.hermes/state/doc-drift/`; `skills/doc-drift-steward` routes proposals for owner/agent review. Run:

```sh
python3 scripts/doc_drift.py --repo . --scope worktree --format md
make doc-drift
make test-doc-drift
```

CI runs the unit tests and prints a read-only report; it does not fail on candidates by default.

Do not auto-edit or auto-merge from phase 1. Session-data curation is a separate privacy-gated lane.

## Communication and AI-slop guardrails

Human-facing answers, docs, and artifacts use the contract in `communication.md`: bottom line first, plain language, one main ask or next step, short structured next-action lists for instructions/follow-ups, and no fabricated citations. The linter is a triage aid, not an AI detector or quality guarantee. Structured next-action communication is a clarity default for instructions/follow-ups; do not label or infer ADHD.

Run:

```sh
make test-communication
make text-lint
```

`make test-communication` runs the linter and hook tests. `make text-lint` prints a report for `docs/factory/communication.md`. High-severity findings block publication by default in CI; warnings are review signals. Hook corrections happen on the next turn and are capped at two; shell hooks do not reliably rewrite the current answer.

## Non-goals

- A single universal app generator for every possible product.
- Building every platform archetype at once.
- A separate wiki or RAG as the source of truth.
- Autonomous high-risk actions (deploy, publish, spend, delete, production-data access, external communication) without human approval.
- Importing the old repository’s domain register as canonical.

## Next steps

1. Review and approve ADR-0002 and the `docs/domain/` foundation.
2. When a real use case is chosen, select one product archetype and write the product brief.
3. Create a product-spec card and pilot the factory path in non-production.
4. Add only the tooling/CI needed for that path. The web use case is intentionally later.
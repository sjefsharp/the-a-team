# Architecture & Design Governance

## Scope and standard basis

This file operationalizes architecture governance for the factory. It defines architectural principles, ADR and technical-contract governance, quality attributes, architectural fitness functions, and traceability between architecture decisions, requirements/contracts, and evidence. It is scoped to factory and product architecture decisions; it is not a certification or a claim that every product must use the same architecture.

Use recognized references where applicable, including architectural decision records, quality-attribute scenarios, and fitness-function practices. No full-method or certification claim is made.

## Authoritative sources

- `docs/factory/CHARTER.md` — mission, principles, lifecycle, non-goals.
- `docs/factory/OPERATING-MODEL.md` — stages, gates, artifact contracts, and handovers.
- `docs/factory/OWNERSHIP.md` — roles, decision rights, review, escalation, and change process.
- `docs/factory/adr/` — architecture, ontology, capability-mapping, and other significant decisions. ADRs are the authoritative architecture decision source.
- `docs/factory/capability-map.yaml` — canonical capability registry; generated map is not canonical.
- `docs/factory/SPEC-DRIVEN-PROCESS.md` — specification versioning, change flow, and acceptance mapping.
- `docs/factory/REQUIREMENTS.md` — requirements quality and traceability.
- Generated Markdown is not canonical; edit sources and regenerate.

## Architecture principles

1. **Reuse before creation** — reuse existing profiles, skills, hooks, tools, docs, and contracts before introducing new architecture assets.
2. **One authoritative source per decision** — an ADR is the source of truth for a significant architecture decision; do not duplicate decisions in prose or comments.
3. **Versioned decisions** — ADRs use immutable IDs (`ADR-NNNN`) and statuses; significant changes need a new ADR or amendment, not silent edits.
4. **Traceability** — every architecture decision that affects behavior or quality must trace to requirements/contracts and to evidence.
5. **Verifiable quality attributes** — quality attributes are defined as architectural fitness functions with status and evidence; an un-evidenced fitness function is not verified.
6. **No redundant architecture sources** — avoid competing architecture docs, ADR duplicates, or parallel design systems for the same scope.
7. **Human review for architecture changes** — ADR/contract changes and fitness-function changes require reviewer and, for high-risk or public-contract changes, human approval.

## ADR and technical-contract governance

- ADR IDs are immutable: `ADR-0001`, `ADR-0002`, etc. Do not reuse or renumber IDs.
- ADR statuses: `accepted`, `superseded`, `proposed`, `withdrawn`. Direction-approved ADRs may use `accepted (direction approved)`.
- Each ADR records context, decision, consequences, alternatives considered, and related ADRs/docs.
- Technical contracts (APIs, schemas, templates) reference the governing ADR(s) and version; contract changes update the related ADR/change record.
- Significant scope, architecture, data, security, operations, or cost changes may need an ADR or capability-registry update in the same change set.

## Quality attributes and fitness functions

Define quality attributes relevant to the change, for example maintainability, security, accessibility, operability, performance, and privacy. For each attribute, record at least one architectural fitness function:

| Fitness Function ID | Quality Attribute | Definition | Status | Evidence IDs |
|---|---|---|---|---|
| FIT-001 | Maintainability | Architecture decisions are documented in ADRs with traceable requirements and evidence | pass | REVIEW-001 |
| FIT-002 | Security | Architecture decisions record security choices and review findings | pass | RUN-001 |
| FIT-003 | Accessibility | Accessibility/responsive decisions are linked to product engineering checks | pass | TEST-001 |

Statuses: `pass`, `fail`, `not-applicable` (only with a reason). Evidence IDs use `TEST-###`, `REVIEW-###`, `OBS-###`, or `RUN-###`.

## Traceability

Use explicit links:

`ADR-NNNN -> Principle IDs -> Contract IDs -> Evidence IDs`

Every significant architecture decision must map to at least one principle, contract, and evidence where applicable. A missing or broken link is a review/CI finding.

## Administrative overhead and reuse

- One PR per checklist item; no new profile, skill, hook, dashboard, service, or external service for this governance change.
- Reuse Markdown, Make targets, CI, ADR conventions, the docs manifest/drift process, and existing validators/tests.
- Add only the architecture-governance checks needed for ADR/fitness-function/traceability structure; do not build a new tool platform.
- Record check runtime/review effort in the PR when measured.
- The capability registry is reassessed in item 16; this change does not create a profile or hook.

## Validation

Run:

```sh
make check-architecture-governance
```

This validates `docs/factory/architecture-governance-example.md` with `scripts/architecture_governance_docs.py` and runs the example unit tests. It checks metadata, ADR IDs, traceability rows, fitness-function IDs/statuses/evidence, and no duplicate IDs. It is a structural check; human/architect/reviewer review still checks necessity, completeness, ambiguity, and trace quality.
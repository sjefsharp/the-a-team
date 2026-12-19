# Specification-Driven Development (SDD)

## Scope and standard basis

This file operationalizes specification-before-code for the factory. It defines the authoritative spec source, versioning, change flow, acceptance mapping, and no-parallel-source rule. It is scoped to Markdown specs in the factory and real product workspaces; it is not a certification or a claim that every product must use the same spec form.

Use recognized software/product engineering concepts as documented references where applicable, including requirements characteristics and traceability from ISO/IEC/IEEE 29148:2018 and quality criteria from IREB CPRE Foundation Level. No full-clause or certification claim is made.

## Authoritative spec source

- For a product, the authoritative spec is `products/<slug>/spec/product-brief.md` or an approved equivalent spec in the product workspace. It is authoritative for that product's scope, requirements, acceptance, and change history within the factory/charter/operating model.
- `docs/factory/spec-template.md` is the factory-level template for specs that are not yet product-specific.
- `docs/factory/REQUIREMENTS.md` is canonical for requirements quality and traceability.
- `docs/factory/OPERATING-MODEL.md` is canonical for stages, gates, artifact contracts, and handovers.
- Generated Markdown (for example `capability-map.md` or `ubiquitous-language.md`) is not canonical; edit the source and regenerate.

Do not create a second competing spec source for the same scope/acceptance. If a product brief already defines scope/acceptance, the spec template must link to it rather than duplicate it.

## Versioning and status

- Identify specs as `name@version` with immutable `major.minor.patch` versions. Do not use `latest`.
- Use status `draft`, `approved`, or `superseded`.
- A version change is a new spec version or an approved change record; do not silently rewrite an approved version without recording the change, reason, and evidence.
- Significant scope/acceptance changes need review/approval and traceability updates; architecture/data/security/ops/cost changes may also need an ADR or relevant register update.

## Change flow

1. **Change request** — state the trigger, affected spec/version, requirements, acceptance criteria, and risk.
2. **Impact analysis** — update spec version/change history, requirements/acceptance links, and downstream design/implementation/test/evidence references.
3. **Review/approval** — reviewer checks scope, ambiguity, testability, traceability, and risk; human approval is required for high-risk/irreversible or public-contract changes.
4. **Implementation/verification** — planning and implementation reference the approved spec/version; acceptance criteria produce evidence IDs.
5. **Acceptance/release** — verify evidence, update release/rollback records, and supersede the prior version/status if appropriate.
6. **Learning** — record what the spec/process should change next, with evidence.

A spec change without an acceptance/evidence or explicit rationale update is incomplete.

## Acceptance mapping

Use explicit links:

`Spec section -> Requirement IDs (FR-###/NFR-###) -> Acceptance IDs (AC-###) -> Evidence IDs (TEST-###/REVIEW-###/OBS-###/RUN-###)`.

- Every spec section that affects behavior or quality must map to at least one requirement, acceptance, and evidence.
- Every acceptance criterion must trace to a spec section/requirement and to evidence when it is approved/verified.
- A missing or broken link is a review/CI finding; an accepted spec with no evidence is not accepted.

## Administrative overhead and reuse

- One PR per checklist item; no new profile/skill/hook or external service for this process.
- Reuse Markdown, Make targets, CI, the requirements validator/tests, the docs manifest/drift process, and existing templates where they fit.
- Add only the spec-specific checks needed for version/status/traceability; do not build a new tool platform.
- Record check runtime/review effort in the PR when measured.
- The capability registry is reassessed in item 16; this change does not create a profile or hook.

## Validation

Run:

```sh
make check-spec
```

This validates `docs/factory/spec-example.md` with `scripts/spec_docs.py` and runs the spec unit tests. The validator checks version/status/metadata fields, requirement and acceptance links, acceptance-mapping rows, and change-history rows. It is a structural check; human/architect/reviewer review still checks necessity, completeness, ambiguity, and trace quality.
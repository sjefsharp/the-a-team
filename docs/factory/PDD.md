# Proof-Driven Development (PDD) — Evaluation and Scoping

## Scope and standard basis

This file defines when and how formal specifications and machine-verifiable correctness proofs are considered alongside SDD, BDD, and TDD. It is scoped to tractable problems where formal methods add demonstrable value; it is not a claim that all factory code must be formally verified.

Use recognized formal-methods concepts where applicable, including specifications, invariants, pre/post-conditions, refinement, and machine-checkable proofs or property tests. No full formal-methods certification or proof-assistant requirement is introduced by default.

## Authoritative sources

- `docs/factory/CHARTER.md` — mission, principles, lifecycle, non-goals.
- `docs/factory/OPERATING-MODEL.md` — stages, gates, artifact contracts, and handovers.
- `docs/factory/OWNERSHIP.md` — roles, decision rights, review, escalation, and change process.
- `docs/factory/REQUIREMENTS.md` — requirements quality and traceability.
- `docs/factory/SPEC-DRIVEN-PROCESS.md` — specification versioning and acceptance mapping.
- `docs/factory/TDD.md` — test loop and test tiers that proofs/companion property tests feed into.
- Generated Markdown is not canonical; edit sources and regenerate.

## Evaluation criteria

Adopt formal specification or proof only when all of the following hold:

1. **Demonstrable value** — the property is safety/security-critical, complex enough that tests alone give low confidence, or a contract boundary where mistakes are costly.
2. **Tractable scope** — the property, state space, or function is small enough to specify and check without unverified assumptions.
3. **Machine-verifiable** — the proof or property is checkable by a tool, reviewer-reproducible test, or exhaustive example; no "proven by inspection" claims.
4. **No unproven claims** — conclusions state what was checked, what was assumed, and what remains out of scope; they do not claim general correctness from a single proof.

## PDD record fields

Each PDD evaluation note records:

- `PDD-###` — immutable evaluation ID.
- `Trigger` — why formal consideration is being made (requirement, incident, contract boundary).
- `Scope` — what is in scope and explicitly out of scope.
- `Method` — formal specification, model check, theorem prover, property-based test, or review.
- `Proof/Test IDs` — `TEST-###`, `REVIEW-###`, `OBS-###`, or `RUN-###` evidence.
- `Status` — `evaluated`, `adopted`, `rejected`, or `superseded`.
- `Conclusion` — what was verified, assumptions, and limitations.

## Relationship to SDD/BDD/TDD

PDD does not replace specifications, behavioral scenarios, or tests. A formal proof or property test is additional evidence linked to the same requirements/acceptance chain. If a proof is not tractable, the outcome is `rejected` with justification, and the item falls back to reviewed testing.

## Administrative overhead and reuse

- One PR per checklist item; no new proof assistant, formal-methods service, profile, skill, hook, dashboard, or external service for this evaluation.
- Reuse Markdown, Make targets, CI, unittest, requirements/spec/BDD/TDD validators, docs manifest/drift process, and existing templates.
- Add only the PDD note checks needed for IDs, scope, and conclusions; do not build a verification platform.
- The capability registry is reassessed in item 16; this change does not create a profile or hook.

## Validation

Run:

```sh
make check-pdd
```

This validates `docs/factory/pdd-example.md` with `scripts/pdd_docs.py` and runs the example unit tests. It checks PDD IDs, trigger/scope/method/conclusion fields, PDD lifecycle statuses, TEST/REVIEW/OBS/RUN evidence IDs, and no overclaimed conclusions. It is a structural check; human/architect/reviewer review still checks necessity, completeness, ambiguity, and trace quality.
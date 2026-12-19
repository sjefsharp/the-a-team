# Behavior-Driven Development (BDD)

## Scope and standard basis

This file integrates behavior-driven development through executable behavioral specifications and acceptance scenarios traceable to approved requirements. It defines a lightweight scenario format, traceability, and validation. It is scoped to Markdown scenarios in the factory and product workspaces; it is not a certification or a claim that every product must use Cucumber/Behave/Gherkin tooling.

Use recognized acceptance-testing concepts where applicable, including Given/When/Then scenarios and traceability from acceptance criteria to evidence. No external BDD framework is required or introduced by default.

## Authoritative sources

- `docs/factory/CHARTER.md` — mission, principles, lifecycle, non-goals.
- `docs/factory/OPERATING-MODEL.md` — stages, gates, artifact contracts, and handovers.
- `docs/factory/OWNERSHIP.md` — roles, decision rights, review, escalation, and change process.
- `docs/factory/REQUIREMENTS.md` — requirements quality and traceability.
- `docs/factory/SPEC-DRIVEN-PROCESS.md` — specification versioning, change flow, and acceptance mapping.
- `docs/factory/ARCHITECTURE-GOVERNANCE.md` — architecture decisions that scenarios may depend on.
- Product brief acceptance criteria — examples use `Given ... when ... then ...` form; see `docs/products/BRIEF-TEMPLATE.md`.
- Generated Markdown is not canonical; edit sources and regenerate.

## Scenario format

Identify scenarios as `SCN-NNN`. Each scenario has exactly one `Given`, one `When`, and one `Then`:

| Scenario ID | Given | When | Then |
|---|---|---|---|
| SCN-001 | the user is logged in | they submit a valid order | an order confirmation is created |

Use present-tense, deterministic, testable step text. Avoid conjunctions that hide multiple behaviors; split into separate scenarios instead.

## Traceability

Use explicit links:

`BR-001 -> AC-001 -> SCN-001 -> TEST-001 -> REVIEW-001 -> RUN-001`

Every scenario must map to at least one requirement, acceptance criterion, and evidence ID where applicable. Every acceptance criterion that is behaviorally testable should have at least one scenario. A missing or broken link is a review/CI finding.

Statuses: `draft`, `approved`, `superseded`. Evidence IDs use `TEST-###`, `REVIEW-###`, `OBS-###`, or `RUN-###`.

## Administrative overhead and reuse

- One PR per checklist item; no new BDD framework, profile, skill, hook, dashboard, service, or external service for this integration.
- Reuse Markdown, Make targets, CI, unittest, requirements/spec validators, docs manifest/drift process, and existing templates.
- Add only the BDD scenario checks needed for IDs, steps, and traceability; do not build a new tool platform.
- Record check runtime/review effort in the PR when measured.
- The capability registry is reassessed in item 16; this change does not create a profile or hook.

## Validation

Run:

```sh
make check-bdd
```

This validates `docs/factory/bdd-example.md` with `scripts/bdd_docs.py` and runs the example unit tests. It checks scenario IDs, Given/When/Then steps, requirement/acceptance/evidence links, and traceability. It is a structural check; human/reviewer review still checks necessity, completeness, ambiguity, and trace quality.
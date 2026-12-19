# Test-Driven Development (TDD)

## Scope and standard basis

This file integrates test-driven development and an automated testing strategy for the factory. It defines the TDD loop, test tiers, traceability from requirements/acceptance to tests and evidence, and CI strategy. It is scoped to the repository's existing Python/unittest tooling; it does not introduce a new test framework, coverage service, or production infrastructure by default.

Use recognized testing concepts where applicable, including test tiers (unit, integration, contract, system, end-to-end, regression) and regression guards. No coverage or certification claim is made.

## Authoritative sources

- `docs/factory/CHARTER.md` — mission, principles, lifecycle, non-goals.
- `docs/factory/OPERATING-MODEL.md` — stages, gates, artifact contracts, and handovers.
- `docs/factory/OWNERSHIP.md` — roles, decision rights, review, escalation, and change process.
- `docs/factory/REQUIREMENTS.md` — requirements quality and traceability.
- `docs/factory/SPEC-DRIVEN-PROCESS.md` — specification versioning, change flow, and acceptance mapping.
- `docs/factory/BDD.md` — behavioral scenarios and acceptance scenarios traceable to requirements.
- Generated Markdown is not canonical; edit sources and regenerate.

## TDD loop

Use the red-green-refactor loop for testable changes:

1. **Red** — write a failing test for the next requirement/acceptance criterion.
2. **Green** — implement the smallest change that makes the test pass.
3. **Refactor** — improve structure while keeping tests passing; update traceability/evidence if scope changes.

Do not implement untested requirements. Do not refactor without passing tests.

## Test tiers

Cover risk-appropriately, not maximally:

| Tier | Purpose | Example |
|---|---|---|
| Unit | verify a single function or module in isolation | `scripts/test_spec_docs.py` |
| Integration | verify modules/workflows together | validator + table helper tests |
| Contract | verify interfaces and traceability tables | `scripts/table_docs.py` row/column contracts |
| System | verify a complete validated artifact end-to-end | `make check-spec` on a spec fixture |
| End-to-end | verify a checklist item end-to-end | PR checks green for one execution-plan item |
| Regression | guard previously fixed failures | re-run validators after refactors |

Address flaky and performance risks by keeping tests deterministic, fast, and hermetic where possible; isolate slow/network-dependent checks or mark them review-only.

## Traceability

Use explicit links:

`BR-001 -> AC-001 -> TEST-001 -> REVIEW-001 -> RUN-001`

Every test tier that covers behavior or quality should map to requirements/acceptance and evidence. Every acceptance criterion that is testable should have at least one test and evidence ID where applicable. The metadata `Requirements`/`Acceptance` and the tier table's `Requirement IDs`/`Acceptance IDs` columns must agree: undeclared IDs and unmapped declared IDs are CI findings.

Statuses: `pass`, `fail`, `not-applicable` (only with a reason). Evidence IDs use `TEST-###`, `REVIEW-###`, `OBS-###`, or `RUN-###`.

## CI strategy

CI runs the existing `make check-*` targets and unittest suites on push/pull request. Add only tiers and checks needed for the change; do not add speculative infrastructure, coverage services, or parallel test platforms. Record check runtime/review effort in the PR when measured.

## Administrative overhead and reuse

- One PR per checklist item; no new test framework, profile, skill, hook, dashboard, service, or external service for this integration.
- Reuse Markdown, Make targets, CI, unittest, requirements/spec/BDD validators, docs manifest/drift process, and existing templates.
- Add only the TDD/test-tier checks needed for tiers, IDs, and traceability; do not build a new tool platform.
- The capability registry is reassessed in item 16; this change does not create a profile or hook.

## Validation

Run:

```sh
make check-tdd
```

This validates `docs/factory/tdd-example.md` with `scripts/tdd_docs.py` and runs the example unit tests. It checks metadata, test tiers, requirement/acceptance mapping, test/evidence IDs, statuses, and traceability. It is a structural check; human/reviewer review still checks necessity, completeness, ambiguity, and trace quality.
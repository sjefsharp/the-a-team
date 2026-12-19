# Requirements Engineering

## Scope and standard basis

This file defines a lightweight Requirements Engineering (RE) capability for the factory: standardized Markdown requirements artifacts, quality checks, and traceability. It is scoped to the factory and real product use cases; it is not a certification or a full process implementation.

Use these standards as documented references, scoped to this repo:

- **ISO/IEC/IEEE 29148:2018 — Systems and software engineering — Life cycle processes — Requirements engineering.** Adopted for the requirements processes/products and characteristics of individual requirements (necessary, unambiguous, complete, singular, feasible, verifiable, correct, conforming) and for requirements traceability.
- **IREB Certified Professional for Requirements Engineering (CPRE) Foundation Level.** Adopted for terminology and quality criteria such as adequate, necessary, unambiguous, understandable, verifiable, feasible, traceable, complete; not a certification claim.

No claim is made that this repo implements every clause of either standard. The subset is defined by this file and the template/validator.

## Terminology

- **Requirement:** a statement of one or more needs, expressed precisely enough to be interpreted in one way and verified at its level.
- **Acceptance criterion (AC):** a testable condition that verifies a requirement or quality attribute.
- **Evidence ID:** a traceable artifact/test/review/release record (`TEST-###`, `REVIEW-###`, `OBS-###`, `RUN-###`, ...).
- **Traceability:** explicit links backward to source/parent requirements and forward to acceptance criteria, design/implementation, and evidence.

## Lifecycle

1. **Derive/state** requirements from the product brief, constraints, standards, and source.
2. **Quality review** each requirement: unique ID, necessary, unambiguous, complete, feasible, testable, traceable.
3. **Baseline/approve** the requirements set; record status `draft`, `approved`, or `superseded`.
4. **Manage/change** requirements with traceability updates and change records.
5. **Verify/accept** with acceptance criteria and evidence; update release/rollback records with evidence IDs.

## Requirements document and template

Use `docs/factory/requirements-template.md`. One requirements artifact per product/context/requirement set, with a unique owner and source. Do not create a second competing requirements source; product briefs remain the source for scope/acceptance, and this artifact links to them.

The requirements table must contain these columns: `ID`, `Type`, `Statement`, `Source`, `Acceptance criteria`, `Evidence IDs`, `Status`, `Ambiguity`, `Testability`.

Quality rules:

- IDs are unique and match `FR-###` for functional or `NFR-###` for non-functional.
- `Type` must be `functional` or `non-functional` and match the ID prefix.
- `Statement`, `Source`, `Acceptance criteria`, `Evidence IDs`, `Status`, `Ambiguity`, and `Testability` must be filled.
- `Status` is `draft`, `approved`, or `superseded`.
- `Ambiguity` is `none`, `low`, or `medium`; `high` fails validation.
- `Testability` is `yes` or `partial`; `no` fails validation.
- `Acceptance criteria` must contain at least one `AC-###`.
- `Evidence IDs` must contain at least one `TEST-###`, `REVIEW-###`, `OBS-###`, or `RUN-###`.

## Traceability

Use IDs as explicit links:

`BR-### -> AC-### -> TEST-###/REVIEW-###/OBS-###/RUN-###` (and design/implementation/work-product IDs where applicable).

- Backward: every requirement must trace to its source/parent requirement or need.
- Forward: every requirement must link to acceptance criteria and evidence.
- Between requirements: link dependencies/refinements when applicable.
- A requirement without evidence is not met; an approved requirement without traceability is a gate failure.

## Validation

Run:

```sh
make check-requirements
```

This compiles/runs the requirement tests and validates `docs/factory/requirements-example.md`. The validator is a structural check; it does not prove that statements are semantically correct. Human/architect/reviewer review still checks necessity, completeness, ambiguity, and trace quality.

## Administrative overhead and reuse

- One PR per checklist item; no new profile/skill/hook or external service.
- Reuse Markdown, Make targets, CI, and the existing docs manifest/drift process.
- Record check runtime/review effort in the PR when measured.
- The capability registry is reassessed in item 16; this change does not create a profile or hook.
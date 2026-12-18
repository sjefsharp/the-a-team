# Product Brief — <slug>

> Copy this into `products/<slug>/spec/product-brief.md`. Replace every `<...>`; where a fact is genuinely unknown, write `unknown — <owner>` rather than guessing. This brief is the specification; code is a hypothesis against it.

- **Status:** draft / approved / superseded
- **Owner:** <name or role>
- **Archetype:** Web (or other)
- **Template/version:** `<template@version>` — TBD until the architect recommends and the sponsor accepts
- **Last updated:** `<date>`

## 1. Problem / opportunity

<Who has what problem, why it matters now, and what the current alternative is. Avoid feature lists here.>

## 2. Users

| User / segment | Need | Context |
|---|---|---|
| <...> | <...> | <...> |

## 3. Outcome and success metric

- **Outcome:** <the change in the user's/business's state>
- **Primary metric:** <metric> — baseline <value>, target <value>, measured by <source>
- **Guardrails:** <cost, latency, accessibility, privacy, or other limits that must not degrade>

## 4. In scope

- <...>
- <...>

## 5. Non-goals

- <explicitly not doing this, and why>
- <...>

## 6. Platform and template

- **Archetype:** Web / API/backend / internal tool / mobile / data-AI
- **Template/version:** pinned, immutable identifier — no `latest`
- **Runtime/hosting assumptions:** <...>
- **Upgrade path:** <how a future template/version change would be delivered>

## 7. Data, privacy, security, compliance

- **Data collected/stored:** <...>
- **Sensitive data / retention / deletion:** <...>
- **Auth/permissions:** <...>
- **Compliance obligations:** <... or "none identified — confirm with sponsor">
- **Security considerations:** <...>

## 8. Integrations / dependencies

- **Internal/external systems:** <...>
- **Contracts/APIs affected:** <...>
- **Vendor/spend commitments:** <... or "none">

## 9. Cost, ops, rollout, rollback

- **Cost/ops assumptions:** <hosting, maintenance, monitoring>
- **Rollout:** <stages, exposure, stop conditions>
- **Rollback:** <what is reverted and how it is verified>

## 10. Acceptance criteria

Each must be testable and linked to evidence (test, review, observation).

1. `AC-001` — <Given ... when ... then ...>
2. `AC-002` — <...>
3. `AC-003` — <...>

### Traceability

Number each acceptance criterion `AC-001`, `AC-002`, ... . Record evidence IDs (`TEST-001`, `REVIEW-001`, `OBS-001`, `RUN-001`, ...) in the change set or release evidence bundle. An acceptance criterion without an evidence ID is not met. Keep `BR-001 -> AC-001 -> TEST-001 -> REVIEW-001 -> RUN-001` style links in release notes/rollback records.

## 11. Quality gates and human checkpoints

- **Required checks:** build, relevant tests, lint/format, security/dependency/secret scanning, review; plus <contract/a11y/performance/data checks as relevant>
- **Risk level:** low / medium / high — <justification>
- **Human approval required for:** <deploy/public launch/auth/payments/privacy/data/external communication/etc.>
- **Routine low-risk pre-approval:** <policy reference or "none">

## 12. Open questions

| Question | Owner | Needed by |
|---|---|---|
| <...> | <...> | <...> |

## Change rule

Significant changes need an ADR or a register update where terms/models change. Keep this brief and any affected product docs in the same change set.
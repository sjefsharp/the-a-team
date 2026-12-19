# Architecture Governance Example — Factory Architecture

Name: Factory Architecture Governance
Version: 0.1.0
Status: draft
Owner: architect
Source/adr: ADR-0001, OPERATING-MODEL.md
Principles: reuse before creation; one authoritative source per decision; versioned decisions; traceability; verifiable quality attributes; no redundant architecture sources; human review for architecture changes
Architecture Decisions: ADR-0001, ADR-0003, ADR-0004
Principle IDs: PRIN-001, PRIN-002, PRIN-003, PRIN-004, PRIN-006
Contract IDs: CONT-001, CONT-002, CONT-003
Fitness Functions: FIT-001, FIT-002, FIT-003
Evidence: REVIEW-001, RUN-001, TEST-001

This fixture is valid for `make check-architecture-governance`; replace it with real architecture decisions, ADRs, contracts, fitness functions, and evidence.

## Architecture principles applied

| Principle | Applied in | Evidence IDs |
|---|---|---|
| Reuse before creation | Product engineering reuses architect/swe/reviewer; no new profile | REVIEW-001 |
| One authoritative source per decision | ADR-0001 is the monorepo/deployable decision source | RUN-001 |
| Versioned decisions | ADRs use immutable `ADR-NNNN` IDs and statuses | TEST-001 |

## Architecture decision traceability

| Architecture Decision ID | Principle IDs | Contract IDs | Evidence IDs |
|---|---|---|---|
| ADR-0001 | PRIN-001, PRIN-002 | CONT-001 | REVIEW-001 |
| ADR-0003 | PRIN-002, PRIN-006 | CONT-002 | RUN-001 |
| ADR-0004 | PRIN-003, PRIN-004 | CONT-003 | TEST-001 |

## Quality attributes and fitness functions

| Fitness Function ID | Quality Attribute | Definition | Status | Evidence IDs | Reason |
|---|---|---|---|---|---|
| FIT-001 | Maintainability | Architecture decisions are documented in ADRs with traceable requirements and evidence | pass | REVIEW-001 |  |
| FIT-002 | Security | Architecture decisions record security choices and review findings | pass | RUN-001 |  |
| FIT-003 | Accessibility | Accessibility/responsive decisions are linked to product engineering checks | pass | TEST-001 |  |
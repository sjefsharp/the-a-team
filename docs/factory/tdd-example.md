# Test-Driven Development Example — Sample Product

Name: Test-Driven Development Example
Version: 0.1.0
Status: draft
Owner: swe
Source/brief: BR-001
Requirements: FR-001
Acceptance: AC-001
Test Tiers: unit, integration, contract, system, end-to-end, regression
Test IDs: TEST-001, TEST-002
Evidence: TEST-001, REVIEW-001, RUN-001
TDD Loop: Red -> Green -> Refactor

This fixture is valid for `make check-tdd`; replace it with real tiers, tests, acceptance links, and evidence.

## Test tiers

| Tier | Purpose | Example | Requirement IDs | Acceptance IDs | Test IDs | Evidence IDs | Status | Reason |
|---|---|---|---|---|---|---|---|---|
| Unit | verify a single function or module in isolation | scripts/test_spec_docs.py | FR-001 | AC-001 | TEST-001 | TEST-001 | pass |  |
| Integration | verify modules/workflows together | validator + table helper tests | FR-001 | AC-001 | TEST-002 | REVIEW-001 | pass |  |
| Contract | verify interfaces and traceability tables | scripts/table_docs.py row/column contracts | FR-001 | AC-001 | TEST-002 | TEST-001 | pass |  |
| System | verify a complete validated artifact end-to-end | make check-spec on a spec fixture | FR-001 | AC-001 | TEST-001 | RUN-001 | pass |  |
| End-to-end | verify a checklist item end-to-end | PR checks green for one execution-plan item | FR-001 | AC-001 | TEST-002 | REVIEW-001 | pass |  |
| Regression | guard previously fixed failures | re-run validators after refactors | FR-001 | AC-001 | TEST-001 | TEST-001 | pass |  |
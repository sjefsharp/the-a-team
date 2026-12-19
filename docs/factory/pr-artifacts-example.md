# Pull Request Artifacts Example — Sample Change

Name: Pull Request Artifacts Example
Version: 0.1.0
Status: draft
Owner: reviewer
Artifact Policy: GitHub PR Artifacts (public preview) via `gh-pr-artifact`; CI workflow logs and validator outputs remain supporting artifacts; no screenshots or visual diffs by default
Evidence Schema: evidence ID, type, source, linked to, status, validator

This fixture is valid for `make check-pr-artifacts`; replace it with real artifact sources and lifecycle.

## Artifact index

| Artifact | Source | Lifecycle | Privacy | Evidence IDs |
|---|---|---|---|---|
| Check/log output | GitHub Actions workflow runs | retained per repository retention | no secrets | RUN-001 |
| Spec validation report | `scripts/spec_docs.py` via `spec-check` | workflow artifact/log | no secrets | TEST-001 |
| Product engineering report | `scripts/product_engineering_docs.py` via `product-engineering-check` | workflow artifact/log | no secrets | TEST-002 |
| Item 12 verification report | `gh pr-artifact publish` to the PR Artifacts tab | PR Artifacts tab; versioned by commit; update by same name | no secrets | RUN-002 |

## Evidence schema

| Evidence ID | Type | Source | Linked To | Status | Validator |
|---|---|---|---|---|---|
| TEST-001 | unit test | scripts/test_spec_docs.py | spec acceptance | pass | unittest |
| TEST-002 | unit test | scripts/test_product_engineering_docs.py | product engineering acceptance | pass | unittest |
| RUN-001 | CI check run | spec-check workflow | PR #43 | success | CI |
| RUN-002 | CI/manual publish | `gh pr-artifact publish` | item 12 verification | success | gh pr-artifact list/view |
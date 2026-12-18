---
id: product-workspaces
scope: "products/**"
owner: factory-owner
status: active
---

# Product workspaces — AGENTS.md

Root and factory core rules apply. This file applies to `products/**`. Add a per-product AGENTS.md only when product-specific rules exist.

## Context index

- `/docs/agents/README.md` for bounded-context cards.
- `/docs/agents/contexts/_template.md` for future product contexts.

## Normative rules

### PROD-SPEC-001 — Brief before code
- **Trigger:** When starting a product or changing its scope.
- **Action:** The agent MUST require a product brief with scope, non-goals, acceptance criteria, risk level, and rollout/rollback expectations. MUST NOT scaffold or write product code before approval.
- **Expected outcome:** The product is specified before implementation; scope changes are explicit.
- **Verification:** Brief/review record; CI where objective.
- **Enforcement:** human/agent review + deterministic scope checks where applicable.

### PROD-GATE-001 — Risk gates and acceptance
- **Trigger:** When changing product deployment, auth, payments, privacy, data, public launch, or acceptance.
- **Action:** The agent MUST apply the agreed risk gates and request human approval where required. MUST NOT treat build passing as acceptance.
- **Expected outcome:** Acceptance is evidence-based; high-risk changes have approved gates/rollback.
- **Verification:** CI/review/approval record; rollback/rollout plan.
- **Enforcement:** deterministic CI where objective + human review.

### PROD-LANG-001 — Product language
- **Trigger:** When defining or using product terms.
- **Action:** The agent MUST use the product register when present; MUST NOT impose a global product glossary. If missing/ambiguous, MUST propose/ask before inventing or renaming.
- **Expected outcome:** Product terms are consistent; factory and product contexts remain distinct.
- **Verification:** YAML/manual register check; review.
- **Enforcement:** deterministic for register checks + human review for semantics.

### PROD-CTX-001 — Product bounded-context changes
- **Trigger:** When adding a product bounded context or agent card.
- **Action:** The agent MUST use `make new-context NAME=KEBAB-CASE SCOPE='PATH/GLOB' OWNS='RESPONSIBILITIES' PUBLISHES='CONTRACTS' CONSUMES='EXTERNAL CONTRACTS'` and MUST NOT hand-edit the card, index, root table, context map, or manifest separately. MUST run `make check-agents` and open a PR. Removal or rename requires a separate migration/review; `make new-context` is creation-only.
- **Expected outcome:** Product context scaffolds and all indexes reconcile; the checker and CI pass.
- **Verification:** `make new-context`, `make check-agents`, PR checks.
- **Enforcement:** deterministic CI + architect/factory-owner review for context-map semantics.

### PROD-CM-001 — PR comment closure
- **Trigger:** Before merge, or when Codex or a reviewer posts PR comments.
- **Action:** The agent MUST run `make check-pr-comments PR=NUMBER`; MUST resolve or reply to every review thread; MUST NOT merge with unresolved Codex comments; a decline needs a rationale; MUST re-run after the latest push. Removal or rename of a context requires a separate migration/review; `make new-context` is creation-only.
- **Expected outcome:** Product PRs do not merge with unresolved review threads; Codex findings are addressed or explicitly declined.
- **Verification:** `make check-pr-comments PR=NUMBER`, native conversation resolution, PR checks.
- **Enforcement:** native ruleset/branch protection + pre-merge script + review.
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
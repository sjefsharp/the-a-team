---
id: factory-core
scope: "factory/**"
owner: factory-owner
status: active
---

# Factory core — AGENTS.md

Root `AGENTS.md` rules apply. This file applies to `factory/**`.

## Normative rules

### FACTORY-TPL-001 — Template/version changes
- **Trigger:** When changing `factory/templates/**`, generated outputs, or template manifests.
- **Action:** The agent MUST update the template version/manifest and add or upgrade a test fixture. MUST NOT change generated output without a version/upgrade note.
- **Expected outcome:** Template changes are reproducible, tested, and traceable to a version.
- **Verification:** Template/build tests; diff/review.
- **Enforcement:** deterministic CI + human review for breaking changes.

### FACTORY-SEC-001 — Secrets/artifacts
- **Trigger:** When changing CI, secrets, artifacts, or production/data access.
- **Action:** The agent MUST NOT commit secrets, build artifacts, or production data. MUST use the repository's secret/environment mechanisms.
- **Expected outcome:** No sensitive/binary data enters the repository; access is scoped and auditable.
- **Verification:** Secret/artifact scans; CI; review.
- **Enforcement:** deterministic CI + human review for production access.

### FACTORY-REL-001 — Independent releases
- **Trigger:** When changing factory core, templates, or shared packages.
- **Action:** The agent MUST preserve independent release/upgrade paths and document impact on products.
- **Expected outcome:** Products can be upgraded without forced synchronized releases; impact is explicit.
- **Verification:** Release/upgrade plan; tests; review.
- **Enforcement:** human/agent review + CI where objective.

### FACTORY-CAP-001 — Capability mapping and profile creation
- **Trigger:** When adding/removing profiles, bots, agents, skills, hooks, tools, or capability decisions; or when a request needs a capability not currently mapped.
- **Action:** The agent MUST update `docs/factory/capability-map.yaml`, run `make check-capability`, and record a decision with demand/evidence, assets checked, gap type, minimal fix, risk, autonomy tier, approval, owner, and rollback. MUST reuse existing assets before creating a profile. MUST NOT create or modify a profile with credentials, external access, production tools, or meaningful cost without explicit human approval. Under T0, MUST NOT create; under T1, only a low-risk internal profile after a dry run and notification.
- **Expected outcome:** Capability changes are auditable, minimal, and within the approved autonomy policy.
- **Verification:** `make check-capability`; registry/generated-map freshness; tests; review; approval record where required.
- **Enforcement:** deterministic CI + human review for T2/high-risk creation.
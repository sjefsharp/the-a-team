---
id: root
scope: repository
owner: factory-owner
status: active
---

# AGENTS.md — the-a-team (root)

## Scope

This file is the baseline for all agents working in this repository. Child AGENTS.md files add local rules. See `docs/factory/agents-map.md`.

## How to use this file
Read this and the nearest child AGENTS.md. RFC 2119 keywords apply only to normative rules. Do not duplicate rules; link. Child conflicts stop and ask; root cannot be weakened.

## Commands

- `make check-agents` — instruction hierarchy/rules.
- `make check-security-alerts` — fail on open code scanning alerts.
- `make check-software-policy` — paid/provider exceptions.
- `make git-check` — workflow guardrails.

## Contexts
| Context | Agent card |
|---|---|
| factory-operations | [factory-operations](/docs/agents/contexts/factory-operations.md) |
## Read next

| If you are… | Read |
|---|---|
| Any task | `/docs/agents/README.md` |
| Factory rules | `/factory/AGENTS.md` |
| Product rules | `/products/AGENTS.md` |
| Software/provider policy | `/docs/factory/software-policy.md` |
| Security controls | `/docs/factory/security-baseline.md` |
| Domain language | `/docs/domain/context-map.md` |
| Git/PR workflow | `/docs/factory/git-workflow.md` |

## Normative rules

### ROOT-SEC-001 — High-risk actions
- **Trigger:** When a task touches credentials, production data, deployment, publication, spending, deletion, or external communication.
- **Action:** The agent MUST stop and request explicit human approval. MUST NOT perform the action.
- **Expected outcome:** No high-risk action occurs without approval; the approval/blocker is recorded.
- **Verification:** Human approval record; tool/command gate where applicable.
- **Enforcement:** deterministic gate for known tool patterns + human review for intent.

### ROOT-SEC-002 — Code scanning gate
- **Trigger:** At the start of a session, before a PR or merge, and after a push to `main`.
- **Action:** The agent MUST run `make security-audit` at session start and report open code scanning alerts. It MUST run `make check-security-alerts` for the PR head before merge and for `main` after push. It MUST fix open alerts or record a dismissal with reason, owner, and expiry; an incomplete CodeQL/Analyze analysis is a failure, not a clean result. It MUST NOT merge with open alerts or an undocumented dismissal.
- **Expected outcome:** Zero open code scanning alerts in scope, or a valid recorded dismissal; `security-gate` passes.
- **Verification:** `make security-audit`, `make check-security-alerts`, the required `security-gate` check, and the PR template checklist.
- **Enforcement:** required CI check; human review for dismissals.

### ROOT-EDIT-001 — Reviewed changes
- **Action:** The agent MUST make changes in a worktree/PR and MUST NOT push directly to `main`.
- **Verification:** branch protection/CI.
- **Enforcement:** deterministic.

### ROOT-QALITY-001 — Acceptance evidence
- **Trigger:** When an agent claims a task is complete or a product is accepted.
- **Action:** The agent MUST provide evidence (test/CI/review/observation) and MUST NOT claim acceptance without it.
- **Expected outcome:** Claims are auditable; unverified claims are rejected.
- **Verification:** CI/review record; evaluator check where applicable.
- **Enforcement:** human/agent review + CI where objective.

### ROOT-LANG-001 — Factory/product language
- **Trigger:** When a change uses or defines a term.
- **Action:** The agent MUST use the factory register in `docs/factory/language.yaml` or the product register; if missing/ambiguous, MUST propose/ask before inventing or renaming.
- **Expected outcome:** Terms are consistent; ambiguities are explicit.
- **Verification:** YAML/manual register check; review.
- **Enforcement:** deterministic for register checks + human review for semantics.

### COMM-001 — Clear, anti-slop, structured communication
- **Trigger:** When drafting any human-facing answer, document, or artifact, especially instructions, task lists, or follow-up requests.
- **Action:** The agent MUST lead with the bottom line; use plain language, active voice, short paragraphs, concrete terms, and one main ask or next step. For task or instruction requests, the agent SHOULD use a short numbered next-action list, usually 1-3 items, with explicit timing when relevant. The agent MUST avoid AI-isms, filler, unsolicited reassurance, sycophancy, and fabricated citations; MUST verify sources and say when something is unverified; SHOULD use structured, one-next-step communication as a clarity default, not as a diagnosis or label. If the user prefers a different style, the agent MUST follow that.
- **Expected outcome:** Human-facing content is clear, accurate, reviewable, and respectful; low-value or unverified content is surfaced rather than smoothed over.
- **Verification:** `make text-lint` on affected content where applicable; citation/link checks; `make check-agents`; reviewer checks of tone and substance; hook tests.
- **Enforcement:** deterministic lint for high-severity patterns plus human/agent review for tone, accuracy, and context.

### ROOT-SCOPE-001 — Repository scope
- **Action:** The agent MUST treat `sjefsharp/the-a-team` as the workspace and `agentic-delivery-lab/agentic-delivery` as out of scope unless explicitly reassigned.
- **Verification:** task context/path check; review.
- **Enforcement:** advisory/human.

### ROOT-CHANGE-002 — AGENTS.md changes
- **Trigger:** When an agent changes an AGENTS.md or the agents map.
- **Action:** The agent MUST use a worktree/PR, update the map when adding/removing a file, and request review. Root baseline changes need factory-owner/architect review; high-risk baseline changes need human approval.
- **Expected outcome:** AGENTS.md changes are reviewed, mapped, and validated.
- **Verification:** CI/pre-commit check; PR review.
- **Enforcement:** deterministic CI + human review for root baseline.
### ROOT-SW-001 — Free, free-to-use, or open source software
- **Trigger:** When adding or changing a dependency, tool, service, model provider, skill, MCP server, plugin, or agent provider.
- **Action:** The agent MUST use open source, free, or free-to-use software by default. Paid-only tools, paid subscriptions, and prepaid credits require a per-named-agent exception recorded in `docs/factory/software-inventory.yaml` and `docs/factory/agent-provider-exceptions.yaml`, with approval, cost cap, and review date. Unknown license, cost, or status fails. ChatGPT MAY be set for a named agent only through this exception; it MUST NOT be a global or default provider. The pending setup is tracked in `docs/factory/todo-chatgpt-providers.md`.
- **Expected outcome:** `make check-software-policy` passes, the inventory/ledger reflects the change, and no unrecorded paid provider is used.
- **Verification:** `make check-software-policy`, `make test-software-policy`, and the CI `software-policy` check.
- **Enforcement:** required CI check; human review for new paid exceptions.
## Code Review Rules
- Before merge, run `make check-pr-comments PR=NUMBER`; resolve only after a reply, fix link, or documented decline, including every Codex thread; re-run after the latest push.
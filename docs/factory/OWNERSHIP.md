# Ownership and Decision Rights

## Roles

| Role | Accountability | Decision rights | Limits |
|---|---|---|---|
| **Human principal** | Business/legal/ethical judgment, product-market fit, budget, data access, high-risk commitments | Final authority; redirect/override/pause anyone; approve high-risk/irreversible actions | — |
| **`factory-owner` agent** | Factory/product portfolio: priorities, scope, acceptance, quality/security/ops risk, template/architecture direction, go/no-go recommendations | Decide within the written charter; approve routine low-risk releases under a pre-agreed policy; recommend high-risk/irreversible actions to the human | No product code ownership; no deploy/publish/spend/delete/external communication/production-data access without human approval; not the independent reviewer |
| **CoS** | Intake, planning, allocation, integration, reporting, coaching | Execute the owner’s priorities; create/assign/coordinate cards; surface risks | Not the accountable owner |
| **Architect** | Design, contracts, ADRs, technical strategy, context/model boundaries | Recommend/document design decisions; advise the owner | No direct production/deploy |
| **SWE** | Assigned product/code work | Implement/tests/docs within the assigned scope | Block/ask on ambiguity, out-of-scope, or high-risk changes |
| **Platform** | CI/CD, infrastructure, observability, security/ops within scope | Execute/infrastructure changes within the assigned scope | No production credentials/direct deploy without approval |
| **Reviewer** | Independent verification, security/quality/ops review | Approve/request changes | No implementation edits unless separately assigned |
| **Product Designer** | User-experience design, interaction states, accessibility/responsive prototypes | Design; hands traceable design decisions to engineering | Pilot scope; no user outreach/public sharing/sensitive data without human approval |
| **Requirements Engineer** | Requirements elicitation, acceptance criteria, traceability | Requirements spec and acceptance criteria; traceability to design/evidence | Scope/acceptance approval with owner |
| **Quality Engineer** | Cross-cutting test strategy, shared fixtures, acceptance/regression automation | Test strategy and reliability; builders own tests with their changes | No self-review as independent reviewer |
| **Security Engineer** | Defensive threat modeling, security requirements/controls, alert triage, remediation evidence | Defensive controls; production/credentials/access rights changes require human approval | Defensive analysis/remediation only; no exploit development/intrusion |

## High-risk / human-approval examples

Production deployment/public launch; payment/auth/privacy/security-critical changes; production data access/migrations; spending or vendor commitments; deletion; external communication; legal/ethical commitments; changes to public contracts/APIs/error codes; anything outside the written charter.

Routine low-risk releases may be pre-approved by the factory-owner under a written policy. The human still gets an audit trail and can override.

## Edit rights / review matrix

| Actor | May edit | Review |
|---|---|---|
| `factory-owner` | Factory charter/operating/portfolio docs, ADRs, factory language register, AGENTS.md/map/authoring | PR/reviewer; human for high-risk |
| Architect | Design notes, context maps, ADRs, technical contracts | PR/reviewer; human for high-risk |
| SWE | Assigned product code/tests/product docs | PR/reviewer; human for high-risk/public contracts |
| Platform | CI/infra/observability/runbooks/platform docs | PR/reviewer; human for production/high-risk |
| Reviewer | Findings only; no implementation edits unless separately assigned | — |
| CoS | Board/plan/coordination records | Human/owner for scope/priority changes |

All edits go through a worktree/PR with branch protection and required review. No direct pushes to main. Significant changes need an ADR. Domain/terminology changes update the relevant register and affected artifacts in the same change set. Communication/AI-slop changes update `docs/factory/communication.md`, the skill, linter/hook tests, and the review rubric as a set; high-severity lint findings block publication by default, while warnings are review signals. Documentation drift phase 1 is read-only: reports are advisory; `review`-mode docs require owner/architect review; there is no auto-edit/auto-merge; session-data curation stays in its separate privacy-gated lane.

`AGENTS.md`/map changes: root baseline changes need factory-owner/architect review; high-risk baseline changes need human approval. Child `AGENTS.md` changes need the directory owner and reviewer. Add/update `docs/factory/agents-map.md` when adding/removing a file.

## Escalation / pause

The factory-owner must escalate to the human when: scope/acceptance is ambiguous; the action is high-risk/irreversible; a legal/ethical/budget/data question arises; a template/architecture choice has portfolio-wide consequences; or the owner lacks authority. The human can pause/override at any time. The factory-owner should have a direct channel to the human and a kill/pause mechanism.

## Change process

1. Propose decision/change with rationale, options, risks, and evidence.
2. Identify affected artifacts and required reviews/ADRs.
3. Implement in a worktree/PR; update docs/tests/register in the same change set where applicable.
4. Independent review; risk-appropriate human approval.
5. Record the decision/decision log and close/link the card.
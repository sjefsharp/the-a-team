# Discovery Brief: Team Workspace and Future Products

Status: provisional. This brief describes the current workspace. It does not define a product domain.

## Purpose

The-a-team is a monorepo workspace for the team and for future products. It is a software factory first: it should make it repeatable to turn a use-case specification into a maintained digital product. It is not yet a product repository.

## Actors

- Human principal: final authority for scope, budget, data, risk, and high-stakes commitments.
- factory-owner: accountable for factory/portfolio direction within the charter.
- CoS: intake, planning, allocation, integration, and coaching.
- architect: boundaries, contracts, ADRs, and domain-model decisions.
- SWE/platform: implementation, build/test, and operations within scope.
- reviewer: independent verification against acceptance and risk gates.
- Future product sponsors, users, and operators: not defined yet.

## Current workflows

1. Intake/product spec: capture problem, users, outcome, scope, non-goals, constraints, success metrics, and risk.
2. Discovery/design: choose product archetype/template, architecture, data/security/ops, and acceptance criteria.
3. Scaffold/generate: create a product workspace from a spec and a pinned template version.
4. Build/test/validate: run required checks and independent review.
5. Release/operate: ship with rollout/rollback, monitor, and handle feedback/incidents.
6. Improve factory: update templates, gates, docs, language, and automation based on evidence.

## Events and artifacts

- Work-item created, assigned, blocked, or completed.
- Product brief or spec approved.
- Template/version selected or changed.
- Design, review, or release decision recorded.
- Term or context definition changed.
- Release, rollout, rollback, incident, or improvement action.

Key artifacts: product brief/spec, ADR, template/version, workspace manifest, tests, review record, release/runbook, and this domain register.

## Invariants

- One canonical source per fact. Generated files are not canonical.
- `factory-operations` is the current bounded context. Product contexts wait for a use case and owner.
- Do not import the old repository’s 104-term register.
- Do not define product terms or a web use case before they are confirmed.
- High-risk or irreversible actions need human approval.
- Independent review is required before acceptance.
- A term change is a domain-model change when it affects meaning, context, or a public contract.

## Open questions

- Should factory operations stay one context, or split product intake from platform/factory delivery?
- Does the template catalog need its own context or stay inside factory operations?
- Who owns product domains later, and what approval path creates a product context?
- Which workflow gets the first model note when the first real use case arrives?

## Explicitly deferred

- Web use case and product brief.
- Product contexts for web, mobile, API, data/AI, or internal tools.
- Full tactical modeling, aggregate design, and a complete context map.
- A wiki or RAG as the source of truth.
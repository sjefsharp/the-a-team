---
description: Use when mapping work or demand to Hermes capabilities, detecting a missing profile/bot/agent, deciding whether to reuse or create, and recording capability decisions with approval and rollback.
name: capability-mapping-steward
---

# Capability mapping steward

## Use when

- A new card, request, or workflow needs a capability that may not exist.
- A tool, permission, profile, skill, or hook is missing, blocked, or repeatedly failing.
- You are deciding whether to reuse an existing profile/agent or create a new one.
- You are doing a periodic capability review or preparing a profile creation.
- A user asks to delegate work, add a bot, or create an agent.

## Inputs

- `docs/factory/capability-map.yaml` — canonical registry.
- `docs/factory/capability-map.md` — readable/generated summary.
- Live inventory: `hermes profile list`, `hermes skills list`, `hermes hooks list`, and relevant Kanban card context.
- Demand evidence: card ID, user request, tool error, repeated pattern, or review date.
- Autonomy tier: T0 propose-only (default), T1 bounded low-risk create, or T2 approval-gated create.
- Constraints: credentials, external access, production tools, cost, data, channels, and blast radius.

## Workflow

1. **Capture demand.** Record the request, card/link, observable evidence, urgency, and what breaks if the capability is missing. Do not rely on a vague label alone.
2. **Load the registry.** Read the canonical YAML and the generated Markdown. Check the autonomy tier, owner, review date, and existing decisions.
3. **Inventory live assets.** Check profiles, skills, hooks, tools, and processes. If a command is unavailable or output is ambiguous, report `unknown`, not `missing`.
4. **Classify the gap.** Use one of: none, skill/knowledge, hook/guard, tool/permission, routing, profile/isolation, or out of scope. Separate a one-off task from a persistent capability need.
5. **Choose the minimal fix.** Reuse an existing profile, skill, hook, tool, or assignment first. Add a skill or hook for knowledge/guard gaps. Provision a tool or least-privilege grant for a tool/permission gap. Assign an existing profile for a routing gap. Create a profile only when identity, isolation, credentials, tools, or workload genuinely require it.
6. **Write a decision record.** Include demand/evidence, assets checked, gap type, minimal fix, risk, autonomy tier, approval, owner, test plan, and rollback. Keep the proposal separate from the canonical registry until approved.
7. **Act within the tier.**
   - T0: stop after a proposal. Do not create.
   - T1: create only a low-risk internal profile with no credentials, no external messaging, and no production tools, after a dry run and notification. Log it.
   - T2 or high-risk: require explicit human approval before creation.
8. **Create, if allowed.** Check name/alias/gateway/skill collisions. Create a minimal profile, install only approved skills/hooks, set the model/provider and tool grants, run a smoke task, update the registry, and request review before production use. Use vault-based credentials only with approval. Keep a rollback path: archive/delete the profile, remove aliases/hooks, and update the registry.
9. **Verify and review.** Run the scanner, smoke task, and relevant checks. Record the result and next review. Report true gaps, false gaps, reuse rate, creations, cost, and incidents.
10. **Maintain.** Update the registry after decisions. Schedule a daily/weekly scan and a weekly human review. Retire stale profiles or capabilities.

## Boundaries

- Do not create a profile for a one-off task, a style preference, or a different prompt unless isolation or tooling requires it.
- Do not auto-create high-risk profiles. Credentials, external access, production tools, and meaningful cost require explicit approval.
- Do not copy production credentials or external bot tokens by default. Use the vault or an approved secret flow.
- Do not treat “not found” from a partial CLI snapshot as proof of absence. Report unknown when evidence is incomplete.
- Do not log raw transcripts or secrets. Use metadata and redacted summaries.
- Clarify “agent” when needed: profile, bot/role assignment, or subagent. The default here is a profile for isolation and a bot/agent assignment for work.
- Reuse existing skills such as `agents-md-steward`, `ddd-modeling`, `domain-language-guardian`, `doc-drift-steward`, and `plain-language-guardian`; do not duplicate their behavior.

## Output

Use a `## Capability review` section with: demand and evidence, assets checked, gap type, minimal fix, decision, autonomy tier, approval, next action, verification, and rollback. Keep it concise and decision-oriented.

## Commands

```sh
python3 scripts/capability_map.py validate --repo .
python3 scripts/capability_map.py generate --repo .
python3 scripts/capability_map.py scan --repo . --format md
python3 scripts/capability_map.py propose --repo . --demand "add a web deployment bot"
make check-capability
```
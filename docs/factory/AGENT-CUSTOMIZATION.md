# Agent Customization Architecture

## Scope and standard basis

This file defines how Hermes agent customizations are structured, versioned, governed, discovered, composed, and distributed across the factory. It covers profiles, skills, hooks, instructions, tools, and workflows as customization surfaces. It is an architecture and governance skeleton only; it does not create a new profile, skill, hook, instruction, tool, or workflow by default.

Use recognized plug-in/extension practices where applicable: self-describing manifests, semantic versioning, explicit triggers, least-privilege loading, and backward-compatible deprecation.

## Authoritative sources

- `docs/factory/AGENTS.md` — root baseline and normative rules.
- `docs/factory/agents-map.md` — agent roles, roster, and mapping.
- `docs/factory/OPERATING-MODEL.md` — stages, gates, artifact contracts, and handovers.
- `docs/factory/OWNERSHIP.md` — roles, decision rights, review, escalation, and change process.
- `docs/factory/SOFTWARE-POLICY.md` — free/OSS/free-to-use policy and paid exceptions.
- `docs/factory/capability-map.yaml` — canonical capability registry; generated Markdown is not canonical.
- `docs/factory/PROFILE-HOOKS.md` — per-profile hook inheritance design.
- `docs/factory/GIT-WORKFLOW.md` — trunk-based flow, PRs, worktrees, cleanup guardrails.
- Generated Markdown and agent maps are not canonical; edit sources and regenerate.

## Architecture model

Customizations are discrete, versioned units with an owner, status, trigger, and load rule. Every customization declares:

| Field | Meaning |
|---|---|
| ID | Stable, unique customization ID (for example `profile:default`, `skill:hermes-agent`, `hook:profile-hooks`). |
| Name | Human-readable name. |
| Type | `profile`, `skill`, `hook`, `instruction`, `tool`, `workflow`, or `manifest`. |
| Version | Semantic version (`major.minor.patch`). |
| Status | `draft`, `proposed`, `adopted`, or `retired`. |
| Owner | Accountable role or person. |
| Triggers | Conditions under which the customization loads or applies. |
| Load Rule | How it is loaded and where it applies (profile, directory, command, hook allowlist). |
| Migration Path | What consumers move to when this customization is deprecated or retired. |

Profiles load only the skills, plugins, cron entries, and memories relevant to that profile. Hooks are allowlisted by exact command and script mtime; `hermes hooks doctor` verifies no drift. Customizations are not active by default unless adopted and allowlisted.

## Versioning model

- Customizations use `major.minor.patch`. Breaking changes to a trigger, load rule, output, or removal increment major; backward-compatible additions increment minor; fixes increment patch.
- Version changes are recorded in the same change set as the customization change. No version bump without a documented change.
- Adopted customizations may be superseded by a new version; the old version moves to `retired` only after consumers have a migration path and a review window.

## Discovery and composition rules

- Discovery is manifest-driven: `scripts/capability_map.py validate` and `scan` check the registry against runtime configuration and report coverage, gaps, duplicates, and drift.
- Composition is explicit: a profile or workflow lists the customizations it uses; no implicit global loading.
- Interoperability: customizations depend only on documented capabilities; cross-profile sharing goes through the default profile or shared helpers (`scripts/common_validator.py`, `scripts/table_docs.py`), not through duplicated copies.
- Progressive disclosure: skills and hooks load only when relevant to the active profile/task; memory stays small and high-signal; reusable procedures go in skills, not memory.

## Governance

- One owner per customization; review date on adopted items; status changes require a PR.
- No duplicate customizations: same ID or same `(Type, Name)` pair is a governance finding resolved by consolidation or retirement with evidence.
- No profile creation outside the T0/T1/T2 policy; no profile is created automatically by this architecture.
- High-risk customization changes (credentials, production data, deployment, spending, deletion, external communication) require explicit human approval under ROOT-SEC-001.
- Architecture changes require human review; low-risk clarifications do not.

## Migration and deprecation

- Every retired customization records a migration path and the consumers moved off it.
- Deprecated customizations remain loadable for one review cycle unless a security finding requires immediate removal.
- Removal is recorded in the same PR as the replacement; no orphan references remain in manifests, hooks, or docs.

## Administrative overhead and reuse

- One PR per checklist item; no new audit service, profile, skill, hook, dashboard, or external service for this architecture.
- Reuse existing profiles, skills, hooks, capability map, software policy, doc drift, git workflow, Make/CI checks, unittest, and validators.
- Add only the manifest/validator checks needed for IDs, versions, statuses, triggers, load rules, and migration paths; do not build a new customization platform.
- Capability mapping is reassessed in item 16; this change does not create a profile or hook.

## Validation

Run:

```sh
make check-agent-customization
```

This validates `docs/factory/agent-customization-example.md` with `scripts/agent_customization_docs.py` and runs the example unit tests. It checks metadata, version/status, customization IDs, duplicate IDs, duplicate type/name pairs, required manifest fields, migration paths, and deprecation policy. It is a structural check; human/architect/reviewer review still checks necessity, completeness, ambiguity, and trace quality.
# Agent Customization Architecture Example — Sample Customizations

Name: Agent Customization Example
Version: 0.1.0
Status: draft
Owner: factory-owner
Architecture Policy: manifest-driven, versioned, least-privilege customization surfaces; no profile created automatically
Versioning Model: semantic versioning with change-set bumps; adopted changes supersede prior versions only after a review window
Discovery Rule: capability map validate/scan plus manifest-driven profile loading; skills load only when relevant
Composition Rule: explicit per-profile customization lists; shared helpers reused, never duplicated
Migration Path: retired customizations record consumers and replacement before removal; deprecation allows one review cycle unless security requires immediate removal
Deprecation Policy: one review cycle for routine retirement; immediate removal only for security findings

This fixture is valid for `make check-agent-customization`; replace it with real customization records.

## Customization manifest

| ID | Name | Type | Version | Status | Owner | Triggers | Load Rule | Migration Path |
|---|---|---|---|---|---|---|---|---|
| profile:default | Default Hermes profile | profile | 1.0.0 | adopted | factory-owner | All sessions | Loads default skills/plugins/cron/memories | None (baseline) |
| skill:factory-docs-validator | Factory docs validator skill | skill | 1.0.0 | adopted | factory-owner | Adding a docs validator for an execution-plan item | Loaded only when relevant via skill_view | None |
| hook:profile-hooks | Per-profile hook bootstrap | hook | 1.0.2 | adopted | factory-owner | pre/post LLM call hooks | Allowlisted commands + mtime; `hermes hooks doctor` | None |
| instruction:root-agents-md | Root AGENTS.md baseline | instruction | 1.0.0 | adopted | factory-owner | All agents in this repository | Root AGENTS.md at 100/100 budget | None |
| workflow:git-workflow | Trunk-based PR/worktree flow | workflow | 1.0.1 | adopted | factory-owner | PR creation/merge/cleanup | `make git-check`, `make check-clean` | None |

## Governance notes

- Owners and review dates are recorded per adopted customization.
- Duplicate IDs or duplicate `(Type, Name)` pairs are consolidated or retired with evidence.
- No new profile, skill, hook, instruction, tool, or workflow is created by this example.

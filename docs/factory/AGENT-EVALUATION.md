# Agent Evaluation & Continuous Improvement

## Scope and standard basis

This file defines a lightweight, reuse-first evaluation and continuous-improvement loop for Hermes agent customizations: profiles, skills, hooks, instructions, tools, workflows, Make/CI checks, docs manifest, and drift process. It establishes the evaluation/regression plan, metrics, drift and conflict detection, evidence retention, and review gates. It is a governance and validation skeleton; it does not create a profile, skill, hook, instruction, tool, or workflow by itself.

Reuse existing capabilities: `capability_map.py validate/scan`, `doc_drift.py` read-only reports, `docs-manifest.json`, `profile-hooks.py`/hooks doctor, `make check-*`, unittest, and code review. No new dashboard, service, or auto-remediation is added.

## Authoritative sources

- `docs/factory/OPERATING-MODEL.md` — stages, gates, artifact contracts, handovers, administrative-overhead guardrails.
- `docs/factory/AGENT-CUSTOMIZATION.md` — customization architecture, versioning, discovery/composition, governance, migration/deprecation.
- `docs/factory/capability-map.yaml` — canonical capability registry; generated Markdown is not canonical.
- `docs/factory/docs-manifest.json` — documentation sources/triggers for read-only drift detection.
- `docs/factory/SOFTWARE-POLICY.md` — free/OSS/free-to-use policy and paid exceptions.
- `docs/factory/GIT-WORKFLOW.md` — trunk-based flow, PRs, worktrees, cleanup guardrails.
- `docs/factory/SECURITY-BASELINE.md` — applied security features and limits.
- Generated Markdown and agent maps are not canonical; edit sources and regenerate.

## Evaluation plan

Run one evaluation per execution-plan item and after any factory/customization change:

1. Record the change set, commit, PR, reviewer, and check runtimes.
2. Run `make check-agent-evaluation` locally and on the PR.
3. Run `make check-capability` to validate and scan the capability registry against runtime configuration.
4. Run `make doc-drift` to produce a read-only documentation-drift report; review candidates as prompts, not verdicts.
5. Run the per-item validator and unit tests; resolve unresolved PR review threads before merge.
6. Record metrics, gaps, conflicts, drift candidates, residual risks, and evidence IDs in the evaluation report.
7. Obtain independent review per item; human review is required for evaluation scope or runtime changes.

Do not claim effectiveness from presence alone. Presence of a check, hook, skill, or doc is evidence of configuration, not demonstrated effectiveness.

## Metrics

- Check runtime per `make check-*` target (seconds).
- Unit test pass/fail counts per validator/test suite.
- Unresolved PR review threads (target: 0 before merge).
- Capability registry status: covered/gap/future counts; duplicate IDs or `(type, name)` pairs (target: none).
- Doc-drift candidates (target: review dispositioned, not auto-edited).
- Hook doctor status per profile (target: clean).
- PR count, review time, and template/upgrade effort (tracked in PRs; simplify if overhead grows).

## Drift detection

Reuse the read-only documentation-drift process:

- `python3 scripts/capability_map.py validate --repo .` — registry validity and asset/runtime consistency.
- `python3 scripts/capability_map.py scan --repo . --offline --format md` — coverage/gap report; regenerate `docs/factory/capability-map.md` only from this output.
- `python3 scripts/doc_drift.py --repo . --scope worktree --format md` — change-to-manifest drift candidates.
- `make check-agents` — AGENTS.md hierarchy, rule count, and map entries.

Drift candidates are prompts for owner/reviewer disposition; a candidate is not proof an edit is needed.

## Conflict detection

- Capability registry: unique capability IDs, unique profile/skill/hook/tool/process names, no duplicate assets unless justified.
- Docs manifest: no duplicate triggers/sources for the same doc path; owner/mode/freshness present.
- Validators: duplicate IDs and duplicate `(type, name)` pairs are rejected by per-item validators (for example `agent_customization_docs.py`).
- Conflicts are recorded in the evaluation report and resolved by consolidation or retirement with evidence, not by silent overwrites.

## Evidence retention

- Retain the evaluation report for each item in the PR (for example `docs/factory/agent-evaluation-report.md`).
- Record evidence IDs (`TEST-###`, `REVIEW-###`, `OBS-###`, `RUN-###`) and trace them to acceptance criteria.
- Keep PR review threads, check outputs, and cleanup evidence until the item is merged and the workspace is clean.
- Do not retain temporary artifacts, migration code, or obsolete planning docs after final acceptance (item 18).

## Review gate

- One PR per checklist item; one logical commit; dedicated worktree.
- Independent subagent validation in a fresh context before checkoff (execution-plan contract).
- All CI checks green, `make check-pr-comments PR=N` zero unresolved threads, then merge per user approval.
- Human review required for evaluation scope or runtime changes; no auto-edit or auto-merge.

## Administrative overhead and reuse

- One PR per item; no new system, dashboard, service, profile, skill, hook, or auto-remediation for evaluation.
- Reuse `make check-*`, unittest, validators, capability map, doc drift, hooks, git workflow, and review tooling.
- Add only the evaluation doc, example fixture, validator, tests, CI workflow, Make targets, manifest/drift entries, and README/OPERATING-MODEL pointers.

## Validation

Run:

```sh
make check-agent-evaluation
```

This validates `docs/factory/agent-evaluation-example.md` with `scripts/agent_evaluation_docs.py`, runs the example unit tests, then runs `make check-capability` and `make doc-drift`. It is a structural check plus reuse-based drift/capability smoke checks; human/reviewer review still checks plan quality, metrics, ambiguity, trace quality, and no overclaimed effectiveness.
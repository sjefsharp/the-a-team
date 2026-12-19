# Agent Evaluation Example — Sample Change

Name: Agent Evaluation Example
Version: 0.1.0
Status: draft
Owner: factory-owner
Evaluation Policy: reuse-first evaluation and continuous improvement; no new profile/skill/hook/tool/workflow; no claim of effectiveness from presence alone
Metrics: check runtime seconds, unit test pass/fail counts, unresolved PR threads (target 0), capability covered/gap/future counts, duplicate IDs and duplicate (type,name) pairs (target none), doc-drift candidates dispositioned, hooks doctor clean per profile, PR count/review time
Drift Detection: capability_map validate/scan, doc_drift.py read-only worktree report, make check-agents AGENTS.md hierarchy; drift candidates are review prompts, not verdicts
Conflict Detection: unique capability IDs and profile/skill/hook names in capability-map.yaml; unique docs-manifest triggers/sources; validators reject duplicate IDs and duplicate (type,name) pairs
Evidence Retention: evaluation report retained in PR with metrics, drift/conflict findings, evidence IDs, residual risks; temporary artifacts removed after merge
Review Gate: one PR per item, independent subagent validation before checkoff, all CI checks green, zero unresolved PR threads, human review for evaluation scope/runtime changes
Sample Report: docs/factory/agent-evaluation-report.md

This fixture is valid for `make check-agent-evaluation`; replace it with real evaluation results per item.

## Evaluation plan

Run one evaluation per execution-plan item and after any factory/customization change. Record change set, commit, PR, reviewer, check runtimes, metrics, gaps, conflicts, drift candidates, residual risks, and evidence IDs. Independent review per item; human review for evaluation scope or runtime changes.

## Metrics

| Metric | Target | Source |
|---|---|---|
| Check runtime | measured per target | `make check-agent-evaluation` |
| Unit tests | pass | unittest per validator |
| Unresolved PR threads | 0 | `make check-pr-comments PR=N` |
| Capability duplicates | none | `make check-capability` |
| Doc-drift candidates | dispositioned | `make doc-drift` |
| Hooks doctor | clean | `hermes -p <profile> hooks doctor` |

## Drift detection

Reuse `capability_map validate/scan`, `doc_drift.py --scope worktree --format md`, and `make check-agents`. No auto-edit; candidates go to owner/reviewer disposition.

## Conflict detection

Unique capability IDs and profile/skill/hook names; unique docs-manifest triggers/sources; validators reject duplicate IDs and duplicate `(type, name)` pairs. Conflicts are resolved by consolidation or retirement with evidence.

## Evidence retention

Sample report `docs/factory/agent-evaluation-report.md` is retained in the PR. Evidence IDs are traced to acceptance criteria. Temporary artifacts are removed after merge.

## Review gate

One PR per item, independent subagent validation before checkoff, all CI green, zero unresolved threads, then merge. Human review for evaluation scope or runtime changes.

## Administrative overhead and reuse

One PR per item; no new system/dashboard/service/profile/skill/hook. Reuse existing Make/CI checks, validators, capability map, doc drift, hooks, git workflow, and review tooling.

## Validation

`make check-agent-evaluation` runs the validator, unit tests, `make check-capability`, and `make doc-drift`.
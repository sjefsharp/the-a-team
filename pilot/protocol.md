# Quality pilot protocol

Status: pre-declared. The pilot runs 10 real repository tasks, alternating ambition-contract and standard treatment.

## Design

- Base: `5028d2b` on `main`.
- One worktree per task, branch `pilot/qNN`, from the same base.
- Treatment:
  - `contract`: read `skills/ambitious-goals/SKILL.md`, output the six-line ambition contract before planning, and use it as the operating frame.
  - `standard`: no skill and no contract.
- Assignment:
  - Contract: Q01, Q03, Q05, Q07, Q09.
  - Standard: Q02, Q04, Q06, Q08, Q10.
- Same repo, base commit, and task format. No cross-task shared worktrees.
- No global hook activation. The hook remains `--shadow` during the pilot.
- No PR, deploy, destructive action, or production change.
- Commit each task in its worktree with a gitmoji commit. Do not push.

## Pre-declared metrics

1. Contract completion: all six lines present.
2. Structural-option rate: at least one delete/replace/redesign/automate option.
3. Baseline/metric availability: current value and target measure named.
4. Outside-check rate: independent test, benchmark, review, or second agent.
5. Rollback/non-goals: named stop or rollback path.
6. Escaped defects: defects found after the task.
7. Rollback burden: rollbacks or partial reverts required.
8. Cost: wall time; token counts are not measured.
9. User/satisfaction: short note on whether the ambition helped or distracted.

## Decision rule

Success: more structural options and better or equal outcomes, without a material increase in escaped defects, rollback burden, or wall time.

Kill: meaningful noise, false ambition, or a cost that exceeds the benefit. A single escaped defect or material rollback burden triggers review.

## Files

- `pilot/tasks.csv` — task list and pre-declared treatment.
- `pilot/results.csv` — per-task results.
- `pilot/summary.md` — aggregate and keep/kill decision.
- `pilot/protocol.md` — this file.

## Completion

Run the tasks, collect results, verify diffs and tests, then write `pilot/summary.md`. Keep the hook in shadow until the decision is recorded.
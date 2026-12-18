# Ambitious goals quality pilot

Status: complete. 10 real repository tasks, 5 contract and 5 standard. The hook remains shadow-only. No global activation.

## Result

| Metric | Contract | Standard |
| --- | --- | --- |
| Tasks | 5 | 5 |
| Contract completion | 5/5 | n/a |
| Structural-option rate | 5/5 | 5/5 |
| Baseline/metric availability | 5/5 | 5/5 |
| Outside check: focused tests/lint | 5/5 | 5/5 |
| Escaped defects | 0 | 0 |
| Rollback burden | 0 | 0 |
| Mean duration | 172.5s | 175.5s |
| Total duration | 862.6s | 877.3s |

Contract tasks: Q01, Q03, Q05, Q07, Q09. Standard tasks: Q02, Q04, Q06, Q08, Q10.

The contract arm was 2.9s per task faster and 14.7s in total, not slower. Both arms had structural options, baseline/metric statements, rollback/non-goals, and focused tests/lint. No escaped defects or material rollback burden.

## Decision

Keep the ambition contract as guidance. Keep the hook in shadow. Run a second pilot before global activation.

This is not a full success under the pre-declared rule: the contract arm did not produce more structural options, and the outside checks were focused tests/lint rather than an independent review or second agent. It is also not a kill: no false ambition, escaped defects, rollback burden, or cost increase appeared.

## Limitations

- Small, repository-local tasks; not user-facing product work.
- No token counts; wall time only.
- No independent reviewer or second agent for every task.
- No live CI, GitHub API, or production environment.
- User/satisfaction notes are self-reported, not measured.
- Q06 used a fake Ruff binary; Q10 used a stubbed `gh`; Q04/Q08 did not run full CI.
- Ten tasks are a pilot, not a large-sample study.

## Next step

Run a second pilot with larger, user-facing tasks, independent review per task, token counts, and at least one live CI check. If that pilot shows more structural options and equal or better outcomes without material cost/defect increase, activate `--brief` for research-complete turns. Otherwise keep the contract as guidance and remove the hook.

## Files

- `pilot/protocol.md`
- `pilot/tasks.csv`
- `pilot/results.csv`
- `pilot/summary.md`
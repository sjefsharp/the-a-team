---
owner: factory-owner
review: 2026-12-25
---

# Ambitious goals pilot

Status: mechanism pilot passed; quality pilot pending. The installed hook is in `--reframe` mode for user-directed auto-reframe. Quality-pilot activation is not approved. No global quality guarantee.

## Mechanism pilot

Run: `python3 scripts/ambition_pilot.py` from the branch worktree.

| Check | Result |
| --- | --- |
| Ten prompt seeds, active reminder mode | 10/10 emitted `AMBIENT AMBITION` |
| Ten prompt seeds, shadow mode | 10/10 logged and verified; 0 stdout lines |
| Brief marker | `[[research-complete]]` and `[[brief]]` emit `AMBITIOUS BRIEF` |
| Brief without marker | No output in `--brief` mode |
| Same-turn dedupe | 1/1 in unit tests |
| Shadow wins over brief | 1/1 in unit tests |
| Empty message | 1/1 no output |
| Malformed JSON fail-open | 1/1 no output |

Unit suite: `python3 -m unittest discover -s scripts -p 'test_ambition_hook.py' -v` — 10 tests pass.

The ten seeds cover speed, deletion, property tests, implicit invariants, CI pipeline replacement, onboarding, support volume, release automation, cloud cost, and product design.

## What this proves

The hook finds a user turn, emits the contract or brief once per turn, deduplicates by turn ID, records shadow decisions, and fails open on malformed input. It is a mechanism check, not evidence that ambitious prompts improve outcomes.

The installed allowlist entry uses `ambition_hook.py --shadow`, so live Hermes calls run the shadow path. `hermes hooks doctor` reports the hook healthy and `hermes hooks test pre_llm_call` includes it with empty model context. A direct shadow payload writes a log line.

## What this does not prove

It does not prove that ambitious goals produce better engineering outcomes, reduce escaped defects, or save time. It also does not measure latency, token cost, or user satisfaction. The quality pilot still needs real tasks.

## Quality pilot design

Run 10 real tasks, alternating:

- 5 tasks with the ambition contract and skill.
- 5 standard tasks without it.
- Same repo/worktree conditions where practical.
- Pre-declare metrics before starting.

Metrics:

- Contract completion: all six lines present.
- Structural-option rate: at least one delete/replace/redesign/automate option.
- Baseline/metric availability: current value and target measure named.
- Outside-check rate: independent test, benchmark, review, or second agent.
- Rollback/non-goals: named stop or rollback path.
- Escaped defects: defects found after the task.
- Rollback burden: rollbacks or partial reverts required.
- Cost: time and tokens relative to the standard arm.
- User/satisfaction: short review note on whether the ambition helped or distracted.

Success: more structural options and better or equal outcomes, without a material increase in escaped defects, rollback burden, or latency/tokens. Kill: meaningful noise, false ambition, or a cost that exceeds the benefit.

## Quality pilot result

10 tasks ran: Q01, Q03, Q05, Q07, Q09 with the contract; Q02, Q04, Q06, Q08, Q10 standard. All 10 passed focused tests/lint; 0 escaped defects and 0 material rollback burden. Structural-option rate was 10/10. Contract completion was 5/5. Mean duration was 172.5s contract vs 175.5s standard; the contract arm was 2.9s per task faster, not slower.

The pre-declared success rule required more structural options and better or equal outcomes. Structural options were equal, not more, and outside checks were focused tests/lint rather than independent review or a second agent. This is therefore keep-with-guardrails, not a full success. Kill was not triggered.

Limitations: small local tasks, no token counts, no independent review per task, no live CI/API, self-reported satisfaction, fake Ruff/stubbed `gh` for some coverage. Full details: `pilot/summary.md`.

## Next step

Run a second pilot with larger user-facing tasks, independent review per task, token counts, and at least one live CI check. If it shows more structural options and equal or better outcomes without material cost/defect increase, activate `--brief` for research-complete turns. Otherwise keep the contract as guidance and remove the hook.

Keep the hook in shadow until the second pilot has results. If it passes, switch the allowlist entry from `--shadow` to active reminder injection or to `--brief` with an explicit research-complete marker, update this document, and run the mechanism suite again. If it fails, remove the hook and keep the skill/policy as guidance.

## Files

- `skills/ambitious-goals/SKILL.md`
- `hooks/ambition_hook.py`
- `scripts/ambition_pilot.py`
- `scripts/test_ambition_hook.py`
- `docs/factory/ambitious-goals.md`
- `factory/AGENTS.md` — `FACTORY-GOAL-001`
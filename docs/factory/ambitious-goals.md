---
owner: factory-owner
review: 2026-12-25
---

# Ambitious goals

Use an ambitious default for work goals: name a larger target, choose a structural move, run the smallest reversible experiment, and require an outside check. Keep the acceptance criterion real; the exaggerated goal is a search amplifier, not a substitute for evidence.

## Scope

Applies to new features, refactors, performance, deletion, reliability, releases, product design, and process change. It does not apply to chit-chat or simple factual questions. Current, version-specific, external, or contested facts still use the research gate.

## Contract

Before planning or acting, use this six-line block:

```text
Ambition: [10x outcome]
Baseline/metric: [current -> target]
Structural move: [delete/replace/redesign/automate]
Smallest experiment: [flag/canary/strangler/rollback]
Proof: [benchmark/property test/formal counterexample/outside judge]
Non-goals/stop: [what not to do; when to stop]
```

If the ambitious option is unsafe, unfalsifiable, or too expensive to measure, say so and choose the best bounded option. Ambition includes knowing when not to be delusional.

## Ambition ladder

1. **Speed** — do the same work faster. Useful, often commodity.
2. **Altitude** — change the outcome beyond the task.
3. **Depth** — use the tools, raw data, and methods of a top professional.
4. **Range** — bring in another field, tool, or crew.

Depth and range create structural change; altitude changes the outcome; speed alone is a baseline. Prefer a structural or outcome-level move when it is safe and measurable.

## Guardrails

- Do not claim 10x/100x without a baseline and metric. Otherwise use a measured 10x or a structural goal.
- Deletion requires usage/dead-code evidence, feature flags or a strangler, contract tests, and a rollback path.
- Property tests need a stated invariant first; use generators and shrinking. Not every bug needs formal proof.
- Formal proof or formal verification only when the problem is tractable and specified. Otherwise say "not proven" and use property tests plus adversarial review.
- Use an outside judge: independent tests, benchmarks, review, or a second agent. Do not let the model grade its own work.
- Destructive, external, production, or irreversible actions require human approval under `ROOT-SEC-001`; CI and branch protection remain authoritative.
- Do not add global web research for ambition. Use the research gate only for load-bearing external facts.

## Implementation

- `skills/ambitious-goals/SKILL.md` carries the decision questions, contract, guardrails, and pilot seeds.
- `hooks/ambition_hook.py` injects an ambient reminder by default. In `--reframe` mode, every substantive user turn gets an `AMBITIOUS REFRAME` block that asks the model to reframe the request in domain-specific terms and apply the ambition contract. In `--brief` mode, an explicit `[[research-complete]]` or `[[brief]]` marker appends an `AMBITIOUS BRIEF`. It is a reminder, not enforcement; the skill and policy remain authoritative.
- `scripts/ambition_pilot.py` runs a 10-case mechanism pilot in active and shadow modes.
- `scripts/test_ambition_hook.py` covers reminder injection, brief-mode triggers, dedupe, shadow precedence, empty input, and fail-open.
- `factory/AGENTS.md` requires the contract for work goals through `FACTORY-GOAL-001`.

The installed hook is in `--reframe` mode for user-directed auto-reframe. It emits `AMBITIOUS REFRAME` on substantive turns and logs nothing in shadow. Quality-pilot activation remains not approved; the hook is not a global quality guarantee.

## Pilot

The mechanism pilot is in `ambitious-goals-pilot.md`. It proves hook wiring, not quality. The 10-task quality pilot is complete with caveats: 5/5 contract completion, 10/10 structural options, 0 escaped defects, 0 material rollback burden, and contract duration equal or lower. It was not a full success because structural options were equal, not more, and outside checks lacked independent review. Full results: `pilot/summary.md`. Keep the contract, keep shadow, run a second pilot before activation.

## Sources

- Felix Riesenberg, “How to be more ambitious: A tutorial for humans with models” — speed/altitude/depth/range, outside judgment, unreasonable goals.
- Lauren Tan, “Prompts should feel a little delusional” — exaggerated goals as search amplifiers, not acceptance criteria.

See `docs/factory/ambitious-goals-pilot.md` for the mechanism results and next pilot design.
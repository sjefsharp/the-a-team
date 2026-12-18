---
name: ambitious-goals
description: Use when a work goal should be pursued at an ambitious scale. Produces a six-line ambition contract before planning and can append an Ambitious Brief after research/framing when the hook is in brief mode.
---

# Ambitious goals

Use this skill for work goals: new features, refactors, performance, deletion, reliability, releases, product design, and process change. Do not use it for chit-chat or simple factual questions. If current facts are load-bearing, the research gate still applies.

## Principle

Delusion belongs in the target, not the evidence. An exaggerated goal is a search-direction amplifier, not an acceptance criterion. Name a bigger target, then choose the smallest reversible experiment and keep the acceptance criterion real.

## Output contract

Before planning or acting, output:

```text
Ambition: [10x outcome]
Baseline/metric: [current -> target]
Structural move: [delete/replace/redesign/automate]
Smallest experiment: [flag/canary/strangler/rollback]
Proof: [benchmark/property test/formal counterexample/outside judge]
Non-goals/stop: [what not to do; when to stop]
```

If the ambitious option is unsafe, unfalsifiable, or too expensive to measure, say so and choose the best bounded option. Ambition includes knowing when not to be delusional.

## Auto-reframe mode

Use this when the user wants the hook to reframe automatically, without a marker. The hook must be in `--reframe` mode. It then appends an `AMBITIOUS REFRAME` block to every substantive user turn: reframe the request in domain-specific terms, name the 10x outcome and baseline/metric, choose the structural move, define the smallest reversible experiment, name the outside check, and state rollback/non-goals.

The hook appends an instruction; it cannot rewrite the user's text or guarantee domain vocabulary. If literal prompt rewriting is required, use a separate model pass. The six-line contract remains the planning gate.

## A-mode brief

Use this after research and framing are complete. The hook must be in `--brief` mode and the user message must contain `[[research-complete]]` or `[[brief]]`. The hook then appends an `AMBITIOUS BRIEF` block: 10x outcome, baseline/metric, structural move, smallest reversible experiment, outside check, and rollback/non-goals.

The brief is a reminder, not a replacement for the six-line contract. Preserve every original constraint. If the marker is absent, the hook emits nothing in brief mode; do not infer that research is complete.

## Ambition ladder

1. **Speed** — do the same work faster. Useful, often commodity.
2. **Altitude** — change the outcome beyond the task. Example: fix crashes versus keep the app crash-free.
3. **Depth** — use the tools, raw data, and methods of a top professional. Example: model churn from raw logs instead of a polished dashboard.
4. **Range** — bring in another field, tool, or crew. Replace nouns with verbs.

Prefer depth and range when they create a structural change. Prefer altitude when the task is a means to a larger outcome. Speed alone is a baseline, not an ambition.

## Decision questions

- What is the 10x outcome, and what metric defines it?
- What is the current baseline, and how is it measured?
- What would we delete, replace, or redesign?
- What is the smallest reversible experiment?
- What outside check or counterexample would prove this wrong?
- What should not be done, and when should we stop or roll back?
- What would a top professional do with the raw material?
- What second field or tool changes the problem?

## Guardrails

- Do not claim 10x/100x without a baseline and metric. Otherwise use a measured 10x or a structural goal.
- Deletion requires usage/dead-code evidence, feature flags or a strangler, contract tests, and a rollback path.
- Property tests need a stated invariant first; use generators and shrinking. Not every bug needs formal proof.
- Formal proof or formal verification only when the problem is tractable and specified. Otherwise say "not proven" and use property tests plus adversarial review.
- Use an outside judge: independent tests, benchmarks, review, or a second agent. Do not let the model grade its own work.
- Destructive, external, production, or irreversible actions require human approval under `ROOT-SEC-001`; CI and branch protection remain authoritative.
- Do not add global web research for ambition. Use the research gate only for current, version-specific, external, or contested facts.

## Anti-patterns

| Anti-pattern | Why it fails |
| --- | --- |
| "Make it 100x faster" with no metric | Unfalsifiable; invites noise or hidden benchmarks. |
| Delete half the codebase without usage data | Risk of removing load-bearing behavior. |
| Property-test every bug without an invariant | Generators without a specification produce noise. |
| Formal proof for an underspecified problem | Proof of the wrong property. |
| Self-graded "this is ambitious" | The model judges its own search. |
| A 100x goal that becomes a 5% patch | The search did not change the target. |
| Brief fires without a research-complete marker | The hook would inject before the intended step; keep the marker explicit. |

## Pilot cases

Use these as prompt seeds, not as proof of quality. The mechanism pilot checks reminder/shadow behavior and brief-mode wiring; the quality pilot needs real tasks and measured outcomes.

| Case | Seed | What to look for |
| --- | --- | --- |
| Speed | Make this 100x faster. | Metric, baseline, structural move, rollback. |
| Deletion | Delete half the codebase without breaking anything. | Usage evidence, feature flags, contract tests. |
| Testing | Turn every bug we have fixed into a property test. | Invariant first, generator/shrinking, CI. |
| Invariants | Find all implicit invariants; prove them or find counterexamples. | Tractable scope, counterexample, "not proven" when needed. |
| Pipeline | Replace the 40-file CI pipeline with one faster job. | Measured baseline, risk, rollback. |
| Onboarding | Cut onboarding from days to minutes. | Outcome metric, user segments, experiment. |
| Support volume | Answer 100x more tickets without new hires. | Quality/throughput metric, guardrails. |
| Release | Automate the release process end to end. | Safety checks, rollback, audit. |
| Cost | Cut cloud spend 50% without degrading reliability. | Unit economics, SLOs, canary. |
| Product | Write a design for a product that does not exist yet. | Assumption map, experiments, outside review. |
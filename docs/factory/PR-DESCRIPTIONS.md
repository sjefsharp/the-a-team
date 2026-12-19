# Visual Pull Request Descriptions

## Scope and standard basis

This file defines concise, accessible, visual-first pull request descriptions for the factory. It aims to minimize human review effort by making purpose, impact, risk, validation, residual risk, and rollback explicit. It does not replace the existing compliance checklist unless a PR demonstrates equivalent evidence.

## Authoritative sources

- `docs/factory/OPERATING-MODEL.md` — stages, gates, artifact contracts, and handovers.
- `docs/factory/OWNERSHIP.md` — roles, decision rights, review, escalation, and change process.
- `docs/factory/PR-ARTIFACTS.md` — artifact sources and lifecycle.
- `docs/factory/INDEPENDENT-VERIFICATION.md` — review route, self-merge limits, and quality gates.
- `docs/factory/TDD.md`, `docs/factory/BDD.md`, `docs/factory/PDD.md` — verification evidence.
- Generated Markdown is not canonical; edit sources and regenerate.

## PR description template

Use this template for each PR:

```markdown
## Summary
One to three sentences: what changed and why.

## Purpose
The requirement, decision, or accepted risk this PR serves.

## Change Impact
What files, workflows, docs, or systems change; user-visible vs internal.

## Blast Radius
Who/what is affected and any migration, config, or operational steps.

## Risk
Low/medium/high with the specific risk and mitigation.

## Validation Status
What passed or failed, with evidence IDs and links to CI/artifacts.

## Residual Risks
Known limitations, unverified areas, and follow-ups.

## Rollback Options
How to revert or disable the change safely.

## Visual Impact
Screenshots, diagrams, before/after links, or "none" with justification.

## Accessibility/Readability
Short paragraphs, clear headings, alt text/link labels, color not sole signal, mobile-readable layout.

## Compliance Checklist
Reference the existing checklist. Add evidence or explain why an item is not applicable.
```

## Visual and risk decisions

- Visual-first means lead with a concise summary and a direct link/artifact where visual impact matters; do not pad the description with decorative images.
- Every visual artifact must have alt text, a link label, and a privacy/security review from `PR-ARTIFACTS.md`.
- State visual impact explicitly, including "none" when no visual change exists.
- State risk and blast radius explicitly; do not infer low risk from a green CI check alone.
- Keep descriptions readable on mobile and at small widths; avoid wide tables or code blocks as the primary explanation.

## Accessibility checks

- Short paragraphs, descriptive headings, and link labels; no ambiguous "click here".
- Images/diagrams have alt text or are replaced by text/links.
- Color is not the only signal; use text or patterns where possible.
- Contrast and text size meet WCAG 2.2 AA-relevant checks for UI changes.
- Tables use headers; code blocks are avoided for explanations unless required.

## Existing compliance checklist

Keep the existing compliance checklist. This template does not remove it. If a PR omits a compliance item, provide evidence or a not-applicable reason. The visual template is additive and must not be used as a substitute for required approvals or high-risk actions.

## Administrative overhead and reuse

- One PR per checklist item; no new audit service, profile, skill, hook, dashboard, or external service for this integration.
- Reuse existing Make/CI checks, unittest, requirements/spec/BDD/TDD validators, docs manifest/drift process, and review tooling.
- Add only the template/accessibility checks needed for PR descriptions; do not build a new authoring platform.
- The capability registry is reassessed in item 16; this change does not create a profile or hook.

## Validation

Run:

```sh
make check-pr-descriptions
```

This validates `docs/factory/pr-description-example.md` with `scripts/pr_descriptions_docs.py` and runs the example unit tests. It checks required metadata, section headings, non-empty purpose/summary/risk/validation fields, and accessibility/readability and compliance-checklist notes. It is a structural check; human/architect/reviewer review still checks necessity, completeness, ambiguity, and trace quality.
---
description: Use when a documentation-drift report exists or after code/file/session changes, to route read-only findings to specialist skills and propose doc updates for review.
name: doc-drift-steward
---

# Doc drift steward (phase 1: read-only)

## Use when

- A `doc_drift.py` report/queue exists and you need to decide what to do with it.
- A turn, session, or file change may have made documentation stale.
- You need to route documentation findings to the right specialist and propose a reviewable update.

## Inputs

- Report: `~/.hermes/state/doc-drift/latest.json` or `latest.md`.
- Manifest: `docs/factory/docs-manifest.json`.
- Changed files/diff, current branch/base, and the repo root.
- Optional session events: durable, de-identified facts only. Do not read raw transcripts or private data.

## Workflow

1. **Orient.** Read the report and manifest. Confirm scope, base, HEAD, and changed files. If the report is missing or stale, run:
   ```sh
   python3 scripts/doc_drift.py --repo . --scope worktree --format md
   ```
   Separate real drift from path noise. A candidate is not automatically an edit.
2. **Classify.** Group by document, owner, and mode (`propose` vs `review`). High-confidence matches get first look; low-confidence broad matches need a explicit reason before action. Do not edit `review`-mode documents without owner/architect review.
3. **Inspect sources.** Use the code, schema, config, ADR, AGENTS.md, language register, or approved decision that actually claims the documented fact. `codebase-inspection` is useful for repository scale/structure, not as a substitute for reading the relevant source. Use `ddd-modeling` for domain-model/ubiquitous-language changes, `domain-language-guardian` for terminology, `llm-wiki` for canonical knowledge/contradictions, `grounded-citations` for external claims, and `agents-md-steward` for AGENTS.md/map/authoring/validation.
4. **Propose.** Make a minimal, reviewable change in a worktree/branch or a patch. Preserve the user’s intent and the original request. Include evidence: changed paths, source facts, and why the doc was stale. If the change is not a real doc change, write “no action” with the reason instead of editing.
5. **Verify.** Run link/anchor checks, documentation builds/tests, command examples, language/term checks, and `make check-agents` when AGENTS.md/map/authoring changed. Re-run the detector after edits. Review the diff for scope creep, generated files, and accidental data.
6. **Log.** Record candidates, decisions, evidence, verification, residual risk, and rollback in local state or the PR. Do not commit raw session logs or sensitive data. Update the manifest only when ownership/triggers genuinely change, with review.

## Boundaries

- Phase 1 is read-only: the detector and hooks do not edit documentation or auto-merge.
- Session data is a separate privacy-gated lane: durable, de-identified facts only; redact secrets/PII; respect consent/retention; no raw transcripts.
- Hooks may detect/queue/log, not write docs. Avoid hook → doc → hook loops with idempotency and exclusion rules.
- Scope starts with repository documentation. Agent profiles/skills/memories follow their own governance, not a generic git diff.

## Output

Use a `## Doc drift review` section with: candidates, evidence, proposed changes, verification, residual risk, and next owner. Keep it concise and decision-oriented.
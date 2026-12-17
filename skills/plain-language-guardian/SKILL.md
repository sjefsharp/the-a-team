---
description: Use when drafting human-facing text or improving clarity, plain language, AI-slop risk, or structured next-action communication, especially for instructions, task lists, and follow-ups.
name: plain-language-guardian
---

# Plain-language guardian

## Use when

- You are drafting an answer, email, README, release note, support reply, training material, or other human-facing text.
- The text needs a clarity, AI-slop, or structured next-action pass.
- You are reviewing another agent's output for tone, substance, or low-value filler.
- You need to decide whether to rewrite, leave as is, or escalate for human review.

## Inputs

- The draft or planned text, audience, purpose, and desired length.
- Any source material or verified links.
- The user's stated style or accessibility preference, if known.
- Local report files: `~/.hermes/state/plain-language/latest.json` or `latest.md`.

## Workflow

1. **Set the audience and goal.** Who reads this? What should they understand or do next? What is the one main ask? If the answer changes materially, ask one clarifying question or state an assumption.
2. **Protect substance first.** Separate facts, inferences, and recommendations. Check every load-bearing number, date, name, and link. If a source is unverified, say so. Do not smooth over uncertainty with confident wording.
3. **Apply the communication contract.** Lead with the bottom line. Use plain language, active voice, short paragraphs, and concrete terms. Make one main ask or next step clear.
4. **Use structured next-action communication for instructions and tasks.** Use a short numbered list, usually 1-3 steps, with timing or a next checkpoint when relevant. Do not label the user or infer a diagnosis. If the user prefers a different style, follow that.
5. **Run the linter.** Use:
   ```sh
   python3 scripts/text_lint.py --file path/to/file --format md
   ```
   For a draft in the conversation, use the hook or a stdin equivalent. Treat warnings as review signals. Treat high-severity findings as blockers for publication unless there is a documented exception.
6. **Audit for AI slop.** Check for substance, not just style. Ask: Would a domain expert find the content useful? Who pays the review cost? Is the output reviewable? Is a volume metric rewarding low-value work? Humanizer patterns can remove tells, but they cannot fix missing evidence or low value.
7. **Rewrite minimally.** Preserve meaning, technical accuracy, and the user's intent. Show a short change summary or diff when the draft is substantive. Do not replace a precise technical term with a vague friendlier word.
8. **Verify.** Run `make check-agents` when governance/AGENTS files changed; run link/anchor checks; run `make test-text-lint`; and have a human or reviewer check tone, accuracy, and context. Re-run the linter after edits.
9. **Report.** State what changed, what remains unverified, and the residual risk. Keep the report concise and decision-oriented.

## Boundaries

- This skill does not diagnose ADHD or any condition. Structured next-action communication is a clarity default, not a label.
- Do not use an AI detector or lint score as proof of authorship, accuracy, or quality.
- Do not auto-edit, auto-publish, or auto-merge. Propose changes and get approval for high-risk actions.
- Do not log raw response text by default. Use local reports with metadata and redaction where possible.
- If the request is legal, medical, financial, or safety-critical, require domain review and explicit uncertainty handling.

## Output

Use a `## Clarity pass` section with: audience, goal, bottom line, structure, changes, verification, residual risk, and next owner. Keep it concise and action-oriented.
# Communication and AI-slop guardrails

## Purpose

Human-facing agent output should be clear, accurate, reviewable, and respectful. This page defines the factory default: lead with the bottom line, use plain language, make one main ask or next step visible, and avoid low-value or unverified content.

This is a communication quality default, not a diagnostic mode. Structured, one-next-step communication is a good default for instructions and follow-ups. Do not label the user, infer a diagnosis, or use ADHD as an explanation for behavior.

## The communication contract

- Lead with the answer or bottom line.
- Use plain language, active voice, and short paragraphs.
- Use concrete terms. Define jargon on first use when it matters.
- Make one main ask or next step clear. For task or instruction requests, use a short numbered list, usually 1-3 items, with an explicit time or deadline when relevant.
- Separate facts, inferences, and recommendations.
- State uncertainty explicitly. Do not invent sources, links, dates, or numbers.
- Avoid AI-isms, filler, unsolicited reassurance, sycophancy, and rhetorical padding.
- If the user prefers a different style, follow that preference.

For complex or ambiguous requests, a short reframe may help, but the answer must still lead with the bottom line and a next action. A reframe is a lens, not a replacement for the answer.

## AI-slop prevention

AI slop is low-effort, high-volume content. People perceive it as lacking quality or meaning. It is not the same thing as all AI-generated content.

People may also call human-written low-quality content slop. The useful questions are whether this was made by a model, what the substance is, who reviews it, and what the reviewer pays.

Prevent slop by:

- Giving agents a clear purpose, audience, and success condition before generation.
- Requiring evidence and provenance for load-bearing claims.
- Reviewing output for substance, not just grammar or tone.
- Making work reviewable: concise scope, visible assumptions, test or source checks, and a clear owner.
- Tracking downstream costs: correction rate, rework, review time, defects, and post-merge incidents.
- Avoiding metrics that reward raw volume, speed, or output count.
- Keeping high-risk or irreversible actions under human approval.

Style linting can catch obvious AI patterns. It cannot prove that text is human-written, accurate, or useful. Human and agent review remains necessary.

## Structured next-action communication

For instructions, task lists, and follow-ups, use a compact structure:

1. Bottom line.
2. What I need from you or what I will do next.
3. A short numbered list, usually 1-3 steps.
4. Timing or next checkpoint when relevant.
5. A note on uncertainty or a source when the claim matters.

This structure helps many people, including people with ADHD. It is not a diagnosis, and you should not use it to assume anything about the user.

If you say this style works better for you, treat that as a communication preference, not a diagnosis. Use it for instructions and follow-ups, and ask whether it should be the default for all messages.

If the user asks for a shorter, longer, more detailed, or more casual response, adapt.

## Hook and lint behavior

- `pre_llm_call` injects a compact communication contract on the first model call of a user turn.
- `post_llm_call` lints the assistant response and logs results. High-severity issues can trigger a next-turn correction, up to two corrections.
- `post_tool_call` lints human-facing files when the tool call supplies a path. It does not auto-edit.
- `on_session_start` and `on_session_end` record session status and a final report.

The hook source is `scripts/plain_language_hook.py`; the installed copy is `~/.hermes/hooks/plain_language_hook.py`. The linter source is `scripts/text_lint.py`.

The linter is a triage tool. It can flag placeholders, broken or placeholder URLs, repeated AI-isms, excessive filler or hedging, long sentences, and structural problems.

It is not an AI detector and not a guarantee of quality.

## Limitations

- Shell hooks observe and correct on the next turn. They cannot reliably rewrite the current answer without a plugin or runtime wrapper.
- Lint rules have false positives and false negatives, especially in technical, legal, poetic, or non-English text.
- ADHD is heterogeneous. A fixed structure can help many people but misfire for others. Ask or follow a stated preference.
- Clear language does not make a claim true. High-stakes claims still need domain review.
- Hook behavior depends on the Hermes version, configuration, and model path. Test it in the actual client.

## Sources

- [AI slop](https://en.wikipedia.org/wiki/AI_slop)
- [Why Slop Matters](https://arxiv.org/abs/2601.06060)
- [Measuring AI "Slop" in Text](https://arxiv.org/abs/2509.19163)
- [AI Slop and the Software Commons](https://arxiv.org/abs/2604.16754)
- [Understood: 10 tips to help your child follow directions](https://www.understood.org/en/articles/10-tips-to-help-your-child-follow-directions)
- [CHADD: Communicating, Paying Bills, and Moving Forward](https://chadd.org/wp-content/uploads/2018/06/ATTN_10_15_Communication.pdf)
- [Berkshire Healthcare/NHS: ADHD and Relationships](https://www.justonenorfolk.nhs.uk/media/r4bahly4/adhd-relationships-adhd-bekrshire-healthcare.pdf)
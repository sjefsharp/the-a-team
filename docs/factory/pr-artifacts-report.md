# Item 12 — Native Pull Request Artifacts Verification

Status: verified
Artifact policy: GitHub PR Artifacts (public preview) via `gh-pr-artifact`; evidence is attached to the PR Artifacts tab, not scattered across comments.
Docs: https://docs.github.com/en/pull-requests/how-tos/review-pull-requests/adding-artifacts-to-a-pull-request
Reference: https://docs.github.com/en/pull-requests/reference/pull-request-artifacts
Extension: github/gh-pr-artifact v0.5.1

## What was checked

- PR Artifacts preview is enabled for the account.
- `gh pr-artifact publish` is available after `gh extension install github/gh-pr-artifact`.
- Native artifacts are Markdown/HTML documents with optional attachments; HTML for rendered reports.
- Publish with the same artifact name updates the artifact instead of duplicating it.
- By default the artifact is associated with the PR head commit; `--commit COMMIT-OID` associates it with a specific revision.
- Review audit trail: `gh pr-artifact list <PR>` and `gh pr-artifact view <PR> <artifact-number>`.
- PR artifacts are not GitHub Actions artifacts; `gh run download` is not used for them.

## Evidence

- `make check-pr-artifacts`: validates the artifact index, evidence schema, privacy labels, and publish-command builder.
- `scripts/pr_artifact_publish.py`: builds and runs `gh pr-artifact publish`; `--dry-run` verifies arguments without calling GitHub.
- `scripts/test_pr_artifact_publish.py`: 7 tests pass (valid default head commit, explicit commit, attachments, invalid PR URL, missing body/attachment, dry-run).
- `.github/workflows/pr-artifacts-publish.yml`: workflow-dispatch path to publish from CI.

## Privacy/security

No secrets, tokens, passwords, or connection strings appear in this artifact. Any secret must be `[REDACTED]`. Secret absence is enforced by `security-gate`/GitGuardian and human review, not by `make check-pr-artifacts`.

Evidence IDs: RUN-002.

## Agent context

- [ ] New/changed context used `make new-context`; `make check-agents` passes.
- [ ] `make check-pr-comments PR=NUMBER` passes; all review threads resolved; Codex comments addressed or explicitly declined.
- [ ] No separate hand edits to the card, index, root table, context map, or manifest.

## Security gate

- [ ] `make security-audit` reviewed; open code scanning alerts are zero or each dismissal has a reason, owner, and expiry.
- [ ] `make check-security-alerts` passes for this PR head, or the PR is blocked until it does.
- [ ] The required `security-gate` check is green.
- [ ] `make check-software-policy` passes.
- [ ] No dismissal is used to hide a fixable workflow permission issue.
## Security gate

- [ ] `make security-audit` reviewed; open code scanning alerts are zero or each dismissal has a reason, owner, and expiry.
- [ ] `make check-security-alerts` passes for this PR head, or the PR is blocked until it does.
- [ ] The required `security-gate` check is green.
- [ ] `make check-software-policy` passes.
- [ ] No dismissal is used to hide a fixable workflow permission issue.
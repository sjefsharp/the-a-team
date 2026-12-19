# End-to-End Factory Validation — Pilot Evidence

Status: illustrative sample; replace with results from each pilot run
Pilot scenario: Minimal end-to-end factory validation: intake through continuous improvement for a documentation/capability change.

## Summary
- Total stages: 6
- Failed stages: 0
- Total elapsed: 4.136s
- Evidence IDs: RUN-004, TEST-004, RUN-005, RUN-006, RUN-007, RUN-008

## Traceability
plan item -> capability-map decision -> implementation -> CI check -> artifact handover -> merge -> operations check -> continuous improvement evaluation

## Gaps and regressions
Remaining justified gaps: product-engineering (Penpot MCP only if a real product needs it), web-pilot (deferred), production-deployment (blocked-high-risk, approval-gated). No regressions detected in this pilot run.

## Independent review
Independent subagent validation required before checkoff; human review/merge approval required.

## Human acceptance
Pending final human acceptance for item 17; not production/deploy/spend.

## Stage results

| Stage | Evidence ID | Command | Passed | Elapsed | Notes |
|---|---|---|---|---|---|
| Intake & acceptance criteria | RUN-004 | `git status --porcelain` | yes | 0.005s | Working tree clean and git status --porcelain output empty before the pilot. |
| Requirements / specification / design | TEST-004 | `make check-capability` | yes | 1.497s | Capability registry valid; generated map fresh; remaining gaps justified in capability-map.yaml decisions. |
| Verification / quality gates | RUN-005 | `make doc-drift` | yes | 0.076s | Read-only documentation-drift report produced; candidates are review prompts, not auto-edits. |
| Agent evaluation gate | RUN-006 | `make check-agent-evaluation` | yes | 1.304s | Evaluation validator, capability scan, and doc drift pass; no claim of effectiveness from presence alone. |
| Artifact handover & human acceptance | RUN-007 | `make check-agents` | yes | 1.187s | AGENTS.md hierarchy, rule count, and agent map pass; human review/merge gate applied to the pilot PR. |
| Operations & continuous improvement | RUN-008 | `python3 scripts/text_lint.py --file docs/factory/communication.md --format md` | yes | 0.067s | Communication/language lint passes on communication.md; no high-severity findings. |

## Details

### Intake & acceptance criteria (RUN-004)
- Command: `git status --porcelain`
- Passed: True (returncode 0)
- Elapsed: 0.005s
- Notes: Working tree clean and git status --porcelain output empty before the pilot.

### Requirements / specification / design (TEST-004)
- Command: `make check-capability`
- Passed: True (returncode 0)
- Elapsed: 1.497s
- Notes: Capability registry valid; generated map fresh; remaining gaps justified in capability-map.yaml decisions.
```
    "proposal_id": "1946386470f0",
    "capability": "web-pilot",
    "decision": "proposal-recorded",
    "approved_by": "test",
    "autonomy": "T0",
    "next_action": "Review the proposal; do not create a profile under T0."
  }
}
```
```stderr
test_register_apply (test_capability_map.CapabilityMapTests.test_register_apply) ... ok
test_register_dry_run (test_capability_map.CapabilityMapTests.test_register_dry_run) ... ok
test_valid_registry (test_capability_map.CapabilityMapTests.test_valid_registry) ... ok

----------------------------------------------------------------------
Ran 15 tests in 1.125s

OK
```

### Verification / quality gates (RUN-005)
- Command: `make doc-drift`
- Passed: True (returncode 0)
- Elapsed: 0.076s
- Notes: Read-only documentation-drift report produced; candidates are review prompts, not auto-edits.
```
- Candidate documents: 0
- Auto-merge: `false`

No changed files were detected.

## Candidate documents

No documentation candidates matched the changed paths.
```

### Agent evaluation gate (RUN-006)
- Command: `make check-agent-evaluation`
- Passed: True (returncode 0)
- Elapsed: 1.304s
- Notes: Evaluation validator, capability scan, and doc drift pass; no claim of effectiveness from presence alone.
```
- Auto-merge: `false`

No changed files were detected.

## Candidate documents

No documentation candidates matched the changed paths.
make[1]: Leaving directory '/home/sjefsharp/Projects/the-a-team.worktrees/fix/end-to-end-factory-validation'
```
```stderr
test_register_apply (test_capability_map.CapabilityMapTests.test_register_apply) ... ok
test_register_dry_run (test_capability_map.CapabilityMapTests.test_register_dry_run) ... ok
test_valid_registry (test_capability_map.CapabilityMapTests.test_valid_registry) ... ok

----------------------------------------------------------------------
Ran 15 tests in 0.774s

OK
```

### Artifact handover & human acceptance (RUN-007)
- Command: `make check-agents`
- Passed: True (returncode 0)
- Elapsed: 1.187s
- Notes: AGENTS.md hierarchy, rule count, and agent map pass; human review/merge gate applied to the pilot PR.
```
python3 -m py_compile scripts/agents_budget.py scripts/validate_root_proposal.py scripts/agents_md_rules.py
python3 -m unittest discover -s scripts -p 'test_agents_budget.py' -v
python3 -m unittest discover -s scripts -p 'test_validate_root_proposal.py' -v
python3 -m unittest discover -s scripts -p 'test_agents_md_budget_hook.py' -v
python3 -m py_compile scripts/repo_context.py
python3 -m unittest discover -s scripts -p 'test_repo_context.py' -v
python3 scripts/check_agents_md.py --repo .
OK: 3 AGENTS.md file(s), 22 rule(s), 3 map entr(y/ies).
```
```stderr
test_root_and_applicable_children (test_repo_context.RepoContextTests.test_root_and_applicable_children) ... ok
test_root_only (test_repo_context.RepoContextTests.test_root_only) ... ok
test_unrelated_sibling_not_included (test_repo_context.RepoContextTests.test_unrelated_sibling_not_included) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.230s

OK
```

### Operations & continuous improvement (RUN-008)
- Command: `python3 scripts/text_lint.py --file docs/factory/communication.md --format md`
- Passed: True (returncode 0)
- Elapsed: 0.067s
- Notes: Communication/language lint passes on communication.md; no high-severity findings.
```
# Language lint

**Status:** none
**Findings:** 0

No high-severity or warning findings.
```


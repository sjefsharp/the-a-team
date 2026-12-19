# End-to-End Factory Validation — Pilot Evidence

Status: illustrative sample; replace with results from each pilot run
Pilot scenario: Minimal end-to-end factory validation: intake through continuous improvement for a documentation/capability change.

## Summary
- Total stages: 6
- Failed stages: 0
- Total elapsed: 3.97s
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
| Intake & acceptance criteria | RUN-004 | `git status --short` | yes | 0.005s | Working tree clean before the pilot; no uncommitted planning or migration artifacts. |
| Requirements / specification / design | TEST-004 | `make check-capability` | yes | 1.245s | Capability registry valid; generated map fresh; remaining gaps justified in capability-map.yaml decisions. |
| Verification / quality gates | RUN-005 | `make doc-drift` | yes | 0.091s | Read-only documentation-drift report produced; candidates are review prompts, not auto-edits. |
| Agent evaluation gate | RUN-006 | `make check-agent-evaluation` | yes | 1.307s | Evaluation validator, capability scan, and doc drift pass; no claim of effectiveness from presence alone. |
| Artifact handover & human acceptance | RUN-007 | `make check-agents` | yes | 1.196s | AGENTS.md hierarchy, rule count, and agent map pass; human review/merge gate applied to the pilot PR. |
| Operations & continuous improvement | RUN-008 | `make lint-files` | yes | 0.126s | Changed-file language/communication lint passes; no high-severity findings. |

## Details

### Intake & acceptance criteria (RUN-004)
- Command: `git status --short`
- Passed: True (returncode 0)
- Elapsed: 0.005s
- Notes: Working tree clean before the pilot; no uncommitted planning or migration artifacts.
```
 M docs/factory/end-to-end-pilot-evidence.md
 M scripts/end_to_end_pilot.py
```

### Requirements / specification / design (TEST-004)
- Command: `make check-capability`
- Passed: True (returncode 0)
- Elapsed: 1.245s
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
Ran 15 tests in 0.867s

OK
```

### Verification / quality gates (RUN-005)
- Command: `make doc-drift`
- Passed: True (returncode 0)
- Elapsed: 0.091s
- Notes: Read-only documentation-drift report produced; candidates are review prompts, not auto-edits.
```
| `docs/factory/END-TO-END-PILOT.md` | factory-owner | propose | high | `source:docs/factory/end-to-end-pilot-evidence.md`<br>`source:scripts/end_to_end_pilot.py`<br>`trigger:docs/factory/end-to-end-pilot-evidence.md`<br>`trigger:scripts/end_to_end_pilot.py` | propose update |
| `docs/factory/end-to-end-pilot-evidence.md` | factory-owner | propose | high | `source:docs/factory/end-to-end-pilot-evidence.md`<br>`source:scripts/end_to_end_pilot.py`<br>`trigger:docs/factory/end-to-end-pilot-evidence.md`<br>`trigger:scripts/end_to_end_pilot.py` | propose update |
| `scripts/end_to_end_pilot.py` | factory-owner | propose | high | `trigger:scripts/end_to_end_pilot.py`<br>`source:scripts/end_to_end_pilot.py` | propose update |
| `scripts/test_end_to_end_pilot.py` | factory-owner | propose | high | `trigger:scripts/end_to_end_pilot.py`<br>`source:scripts/end_to_end_pilot.py` | propose update |
| `README.md` | factory-owner | propose | medium | `trigger:docs/factory/**`<br>`trigger:scripts/**` | propose update |
| `docs/factory/README.md` | factory-owner | propose | medium | `trigger:docs/factory/**`<br>`source:docs/factory/**` | propose update |

Phase 1 is read-only: proposals need owner/agent review. Session-data curation is a separate privacy-gated lane.
```

### Agent evaluation gate (RUN-006)
- Command: `make check-agent-evaluation`
- Passed: True (returncode 0)
- Elapsed: 1.307s
- Notes: Evaluation validator, capability scan, and doc drift pass; no claim of effectiveness from presence alone.
```
| `docs/factory/end-to-end-pilot-evidence.md` | factory-owner | propose | high | `source:docs/factory/end-to-end-pilot-evidence.md`<br>`source:scripts/end_to_end_pilot.py`<br>`trigger:docs/factory/end-to-end-pilot-evidence.md`<br>`trigger:scripts/end_to_end_pilot.py` | propose update |
| `scripts/end_to_end_pilot.py` | factory-owner | propose | high | `trigger:scripts/end_to_end_pilot.py`<br>`source:scripts/end_to_end_pilot.py` | propose update |
| `scripts/test_end_to_end_pilot.py` | factory-owner | propose | high | `trigger:scripts/end_to_end_pilot.py`<br>`source:scripts/end_to_end_pilot.py` | propose update |
| `README.md` | factory-owner | propose | medium | `trigger:docs/factory/**`<br>`trigger:scripts/**` | propose update |
| `docs/factory/README.md` | factory-owner | propose | medium | `trigger:docs/factory/**`<br>`source:docs/factory/**` | propose update |

Phase 1 is read-only: proposals need owner/agent review. Session-data curation is a separate privacy-gated lane.
make[1]: Leaving directory '/home/sjefsharp/Projects/the-a-team.worktrees/fix/end-to-end-factory-validation'
```
```stderr
test_register_apply (test_capability_map.CapabilityMapTests.test_register_apply) ... ok
test_register_dry_run (test_capability_map.CapabilityMapTests.test_register_dry_run) ... ok
test_valid_registry (test_capability_map.CapabilityMapTests.test_valid_registry) ... ok

----------------------------------------------------------------------
Ran 15 tests in 0.764s

OK
```

### Artifact handover & human acceptance (RUN-007)
- Command: `make check-agents`
- Passed: True (returncode 0)
- Elapsed: 1.196s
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
Ran 4 tests in 0.228s

OK
```

### Operations & continuous improvement (RUN-008)
- Command: `make lint-files`
- Passed: True (returncode 0)
- Elapsed: 0.126s
- Notes: Changed-file language/communication lint passes; no high-severity findings.
```
python3 scripts/lint_changed.py --base origin/main

```


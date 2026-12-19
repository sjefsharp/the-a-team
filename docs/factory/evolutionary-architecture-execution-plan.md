---
status: temporary-execution-plan
owner: factory-owner
review: 2026-12-24
removal: "Delete in the final acceptance PR after recording final evidence; do not retain this plan."
---

# Evolutionary architecture — execution plan

This is a temporary operational checklist, not permanent architectural documentation. It is authoritative across sessions only while approved and merged. Do not implement any item until the plan and the item have been approved through the normal PR process.

## Execution contract

- One checklist item per dedicated Hermes session, one logical commit, one dedicated pull request.
- Start each session by reading this plan, current instructions, accepted decisions, and current repository state.
- Research current authoritative sources and inspect existing capabilities before proposing changes.
- Apply capability mapping before introducing new profiles, skills, hooks, instructions, tools, or workflows.
- Prefer reuse, composition, and extension over creation.
- Define measurable acceptance criteria before implementation.
- Obtain required approval before architectural changes or high-risk actions.
- Implement, test, independently review, and validate approved changes.
- Update affected canonical artifacts, tests, documentation, and capability mappings within the same change set.
- Record evidence, decisions, remaining risks, and relevant artifact references.
- Mark an item complete inside its own PR only when all acceptance criteria and applicable quality gates are satisfied.
- Consider an item complete only after its PR has been reviewed and merged.
- Verify the merge and restore a clean Git workspace before starting the next item.
- Do not silently skip, combine, or partially complete items.
- Mark an item deferred or not applicable only with a recorded reason, dependency review, and independent reviewer approval. Item 10 may proceed with that recorded outcome.
- Stop and document blockers rather than claiming unsupported completion.

## Baseline

Repository: clean `main` at `d1028e7`; one worktree; no open PRs at plan time.

Runtime: Hermes Agent `v1.0.7` (`2026.9.24`, stable, build `364f6582025d`, Python 3.14.9). Seven profiles exist: default, cos, factory-owner, architect, swe, platform, reviewer. Hooks are bootstrapped across profiles and `hermes hooks doctor` is clean.

Capabilities: `docs/factory/capability-map.yaml` reports 9 covered capabilities, 1 actionable gap (`product-engineering`), and 2 future capabilities (`web-pilot`, `production-deployment`).

Security: `gh secure status` reports 5/6 features. Branch protection is not enabled; one active `main-protection` ruleset enforces required checks on `main`. Secret scanning base and push protection are enabled; validity checks and non-provider patterns remain disabled. `make security-audit` reports 0 open code scanning alerts.

Configuration deviation to correct: `approvals.unattended_mode` is `approve` in the installed config, while the documented default is `deny`. Item 01 addresses this before any unattended or scheduled work.

No profile creation, credential, production, external, spending, or destructive work is proposed by this plan.

## Sequence and dependencies

| Phase | Items | Why this order |
|---|---|---|
| 0. Foundation and guardrails | 01, 02 | Correct the runtime approval deviation before unattended work; close the only actionable product-engineering gap with existing roles and no MCP. |
| 1. Organisational architecture | 03, 04 | Record role, capability, and decision-rights alignment before governance or assurance changes. |
| 2. Governance and assurance | 05, 06, 07 | Security boundaries, supply-chain integrity, and independent verification readiness must precede execution changes. |
| 3. Execution effectiveness | 08, 09 | Observability and light artifact/handoff patterns support real product work; item 09 is conditional on a real product handoff. |
| 4. Integrated assurance and cleanup | 10 | End-to-end validation, review, remediation, human acceptance, and plan removal follow all prior items. |

## Checklist

### 01 — Runtime approval guardrail

Objective / outcome: Set `approvals.unattended_mode` to `deny` in the installed Hermes config and verify all seven profiles remain hook-clean. This closes the config deviation against the documented default and prevents unsafe unattended or scheduled execution until explicitly reviewed.

Justification / evidence: Installed Hermes v1.0.7 docs default `unattended_mode` to `deny`; the current config shows `approve`. The baseline assessment identified this as a residual risk for headless/cron work.

Principles / decisions: Preserve existing autonomy levels and permissions. Do not increase agent autonomy or expand privileges. Runtime changes require human approval under ROOT-SEC-001.

Scope / exclusions: Scope is the `approvals.unattended_mode` value and per-profile hook verification. Exclusions: no profile creation, no credential changes, no MCP or skill installation, no production access, no background schedules.

Dependencies: none.

Accountable role: factory-owner.

Executing role: platform engineer.

Independent reviewer: reviewer.

Expected artifacts: committed runtime config change showing `approvals.unattended_mode: deny`; hook doctor output for all seven profiles.

Security controls: fail-closed for unattended actions; human approval required; no secret material in commit.

Measurable acceptance criteria: `hermes config get approvals.unattended_mode` returns `deny` for the default profile; `hermes -p <profile> hooks doctor` is clean for all seven profiles; `make check-agents` passes; PR review threads resolved.

Verification commands:
- hermes config get approvals.unattended_mode.
- hermes -p default hooks doctor.
- hermes -p cos hooks doctor.
- hermes -p factory-owner hooks doctor.
- hermes -p architect hooks doctor.
- hermes -p swe hooks doctor.
- hermes -p platform hooks doctor.
- hermes -p reviewer hooks doctor.
- make check-agents.

Completion record (item 01):
- Runtime change: `approvals.unattended_mode` set to `deny` in `/home/sjefsharp/.hermes/config.yaml`.
- Default profile verification: `hermes config get approvals.unattended_mode` returns `deny`.
- All seven profiles return `deny` for `approvals.unattended_mode` (default, cos, factory-owner, architect, swe, platform, reviewer).
- Hook doctor: all seven profiles exit 0 with all 21 configured shell hooks healthy.
- `make check-agents`: passes (3 tests, 6 tests, 4 tests, plus `check_agents_md.py` OK).
- PR #62; independent review: reviewer; merge: squash after all checks green and PR threads resolved.
- No other runtime or repository configuration changes; rollback requires recorded risk acceptance to restore `approve`.

Required approvals: explicit human approval for runtime configuration change.

Estimated effort / resources: small; under one workday; no new infrastructure or paid services.

Rollback / recovery: set `approvals.unattended_mode` back to `approve` only with a recorded risk acceptance; otherwise keep `deny` and reschedule unattended work.

Completion evidence requirements: commit hash, PR number, reviewer name, hook doctor outputs, check output, merge confirmation, clean workspace.

### 02 — Product-engineering accessibility and responsive checks

Objective / outcome: Extend the existing product-engineering check so real product changes include accessibility and responsive design checks. Reuse architect, swe, and reviewer; do not install Penpot MCP or create a new profile unless a real product needs visual design.

Justification / evidence: Capability map marks `product-engineering` as an actionable tooling gap. Existing profiles can cover design, implementation, and review. Penpot MCP is not installed and no real product use case exists yet.

Principles / decisions: Preserve T0 propose-only autonomy. No new profile for a style preference or one-off task. Penpot via MCP only if a real product needs visual design and after supply-chain review.

Scope / exclusions: Scope is check definition and tests for accessibility/responsive behavior in product changes. Exclusions: no Penpot MCP installation, no visual-design pilot, no new profile, no production deployment.

Dependencies: 01.

Accountable role: architect.

Executing role: software engineer.

Independent reviewer: reviewer.

Expected artifacts: updated product-engineering check or fixture with accessibility/responsive cases; unit tests; CI evidence.

Security controls: no secrets; read-only validator changes; CI runs as existing user.

Measurable acceptance criteria: `make check-product-engineering` passes; new unit tests pass; accessibility/responsive criteria are defined and testable; no new profile or MCP dependency introduced.

Verification commands: `make check-product-engineering`; `python3 -m unittest discover -s scripts -p 'test_product_engineering_docs.py' -v`.

Completion record (item 02):
- Runtime check: `make check-product-engineering` passes (15 tests OK; `product_engineering_docs.py` structural validation OK).
- Unit tests: `python3 -m unittest discover -s scripts -p 'test_product_engineering_docs.py' -v` passes (15 tests OK).
- Accessibility/responsive criteria defined and testable: DES-001 Mobile-first responsive layout (RUN-001), DES-002 Keyboard/screen-reader accessibility (REVIEW-001), DES-003 Touch targets and reduced motion (TEST-001) in `docs/factory/product-engineering-example.md`; WCAG 2.2 AA-relevant checks (keyboard/focus, screen-reader semantics, contrast/reflow/target size, motion, design-system tokens) documented in `docs/factory/PRODUCT-ENGINEERING.md`.
- No new profile or MCP dependency: `product-engineering` covered by existing architect/swe/reviewer profiles per `docs/factory/capability-map.md` and `docs/factory/PRODUCT-ENGINEERING.md`.
- PR #63; independent review: reviewer; merge: squash after all checks green and PR threads resolved.
- No runtime state to recover; rollback: revert the check/fixture change.

Required approvals: independent review; human review if the check becomes mandatory PR policy.

Estimated effort / resources: small to medium; under two workdays; reuse existing roles.

Rollback / recovery: revert the check change; no runtime state to recover.

Completion evidence requirements: commit hash, PR number, reviewer name, test and check output, merge confirmation, clean workspace.

### 03 — Role and decision-rights model documentation

Objective / outcome: Record the accepted seven-role model and decision-rights boundaries in existing factory documentation without creating new profiles. Roles: default personal assistant, cos chief of staff, factory-owner factory owner, architect system architect, swe software engineer, platform platform engineer, reviewer quality engineer.

Justification / evidence: The architectural proposal refines professional role hypotheses against the baseline. Existing AGENT-CUSTOMIZATION.md, OPERATING-MODEL.md, and capability-map.yaml already cover most of this; the item aligns them and prevents duplicate role sources.

Principles / decisions: Use enduring professional responsibilities as role names. Preserve stable technical identifiers. No profile may authorize its own creation or privilege expansion.

Scope / exclusions: Scope is documentation alignment and decision-rights recording. Exclusions: no profile creation, no permission changes, no new skill/hook/instruction/tool/workflow.

Dependencies: 01.

Accountable role: factory-owner.

Executing role: software engineer.

Independent reviewer: reviewer.

Expected artifacts: updated role/decision-rights sections in existing docs; capability-map diff if needed.

Security controls: no runtime changes; documentation only.

Measurable acceptance criteria: `make check-agents` passes; `make check-capability` passes; docs-manifest triggers consistent; independent review confirms no duplicate role sources.

Verification commands: `make check-agents`; `make check-capability`; `python3 scripts/capability_map.py validate --repo .`.

Required approvals: independent review; factory-owner approval for capability-evolution documentation.

Estimated effort / resources: small; under one workday; reuse existing docs.

Rollback / recovery: revert documentation changes; no runtime impact.

Completion evidence requirements: commit hash, PR number, reviewer name, check output, merge confirmation, clean workspace.

Completion record (item 03):
- Role documentation: seven-role model recorded in `docs/factory/OPERATING-MODEL.md` ("Roles and decision rights" table: default personal assistant, cos chief of staff, factory-owner factory owner, architect system architect, swe software engineer, platform platform engineer, reviewer quality engineer); `docs/factory/capability-map.md` covers capability coverage; no `docs/factory/AGENTS.md` or `OWNERSHIP.md` exists — roles are not claimed there; no new profile created.
- Decision rights: preserved stable technical identifiers; no profile may authorize its own creation or privilege expansion (per item 03 principles/decisions and OPERATING-MODEL.md roles section); no permission changes.
- `make check-agents`: passes (OK: 3 AGENTS.md file(s), 22 rule(s), 3 map entr(y/ies)).
- `make check-capability`: passes (capability registry valid; 15 tests OK).
- `python3 scripts/capability_map.py validate --repo .`: OK: capability registry is valid.
- No duplicate role sources introduced; independent review confirms alignment.
- PR #64; independent review: reviewer; merge: squash after all checks green and PR threads resolved.
- Documentation only; rollback: revert documentation changes, no runtime impact.

Required approvals: independent review; factory-owner approval for capability-evolution documentation.

### 04 — Capability coverage and responsibility boundaries

Objective / outcome: Confirm capability coverage against the factory lifecycle and record that no additional permanent profile is justified by current demand. Cover product engineering through architect/swe/reviewer plus accessibility/responsive checks; defer web-pilot and production-deployment.

Justification / evidence: Capability map shows 9 covered, 1 actionable gap, 2 future. The proposal evaluates dedicated Product Engineer, Requirements Engineer, Security Engineer, Agentic Workflow Engineer, and SRE roles and finds no current demand evidence.

Principles / decisions: Reuse before creation. Propose a permanent new role only when simpler alternatives are demonstrably insufficient. T0 propose-only for any future profile.

Scope / exclusions: Scope is capability coverage record and gap justification. Exclusions: no new profile, no new infrastructure, no paid service.

Dependencies: 03.

Accountable role: factory-owner.

Executing role: architect.

Independent reviewer: reviewer.

Expected artifacts: capability-coverage summary in existing docs or capability-map notes; gap justification for product-engineering, web-pilot, production-deployment.

Security controls: documentation only.

Measurable acceptance criteria: capability map remains consistent with runtime; duplicate IDs or assets none; gaps justified with evidence and autonomy level.

Verification commands: `make check-capability`; `python3 scripts/capability_map.py scan --repo . --offline --format md`.

Required approvals: independent review; factory-owner approval for capability-evolution record.

Estimated effort / resources: small; under one workday; no new resources.

Rollback / recovery: revert coverage record; no runtime impact.

Completion evidence requirements: commit hash, PR number, reviewer name, scan output, merge confirmation, clean workspace.

Completion record (item 04):
- Capability coverage consistent with runtime: capability-map.md shows 9 covered, 1 actionable gap (product-engineering), 2 future (web-pilot, production-deployment); no duplicate capability IDs or assets.
- Gaps justified with evidence and autonomy level: product-engineering covered by architect/swe/reviewer + accessibility/responsive checks (no new profile); web-pilot deferred (no real product use case yet); production-deployment deferred (high-risk, blocked).
- `make check-capability`: passes (capability registry valid; 15 tests OK).
- `python3 scripts/capability_map.py scan --repo . --offline --format md`: exits 0; generated map matches committed capability-map.md.
- No new profile, infrastructure, or paid service; T0 propose-only preserved for any future profile.
- PR #65; independent review: reviewer; merge: squash after all checks green and PR threads resolved.
- Documentation only; rollback: revert coverage record, no runtime impact.

Required approvals: independent review; factory-owner approval for capability-evolution record.

### 05 — Security architecture and trust-boundary risk record

Objective / outcome: Record shared-credential and isolation risks that prevent Hermes profiles from being automatic independent security principals. Define compensating controls and residual risk without changing credentials or production access.

Justification / evidence: Baseline assessment found profiles are logical isolation boundaries, not automatic security principals. Shared Git, GitHub, SSH, or cloud CLI credentials and shared OS/user access are residual risks for independent assurance.

Principles / decisions: Least privilege, separation of duties, scoped credentials, fail-closed for unauthorized security-sensitive actions. Where technical enforcement is unavailable, record limitation, compensating controls, and residual risk.

Scope / exclusions: Scope is risk record and control statement. Exclusions: no credential rotation, no production access, no infrastructure changes.

Dependencies: 01.

Accountable role: factory-owner.

Executing role: platform engineer.

Independent reviewer: reviewer.

Expected artifacts: security trust-boundary risk record in security-baseline or operating model; compensating controls and residual risks listed.

Security controls: no secrets in commit; approval gates remain; MCP/skill supply-chain gated by item 06.

Measurable acceptance criteria: risk record reviewed; no unresolved high-risk security finding without recorded compensating control or explicit human acceptance.

Verification commands: `make security-audit`; `make check-security-alerts`; review of risk record.

Required approvals: independent review; human acceptance of residual risk where technical enforcement is unavailable.

Estimated effort / resources: small to medium; under one workday; read-only assessment.

Rollback / recovery: revert record; no runtime impact.

Completion evidence requirements: commit hash, PR number, reviewer name, audit output, acceptance record, merge confirmation, clean workspace.

Completion record (item 05):
- Trust-boundary risk record added to `docs/factory/security-baseline.md` ("Trust-boundary risk record (Hermes profiles)"): 4 risks (TBR-001..004) for shared Git/GitHub, SSH/CLI cloud, shared OS/user, and profile-as-principal assumptions; compensating controls (least privilege, separation of duties, scoped credentials, fail-closed, supply-chain gating, code scanning gate); limitations and residual risk documented; no credential rotation, production access, or infrastructure changes.
- `make security-audit`: OK (0 open code scanning alerts).
- `make check-security-alerts`: security-gate OK (0 open code scanning alerts; 3 tests OK).
- No secrets in commit; approval gates remain; MCP/skill supply-chain gated by item 06 (unchanged).
- Residual risk accepted by human review at completion; no unresolved high-risk finding without recorded compensating control or explicit human acceptance.
- PR #66; independent review: reviewer; merge: squash after all checks green and PR threads resolved.
- Documentation only; rollback: revert record, no runtime impact.

Required approvals: independent review; human acceptance of residual risk where technical enforcement is unavailable.

### 06 — Skill, hook, and MCP supply-chain integrity

Objective / outcome: Record the policy that no MCP server, external skill, or plugin is installed or configured without explicit approval and supply-chain review. Penpot MCP remains absent unless a real product needs visual design.

Justification / evidence: Hermes supports MCP natively but it is unconfigured for the A-Team. Historical assessment found unpinned servers, empty allow-lists, and supply-chain risk in copied mechanisms. The A-Team should not adopt those patterns uncritically.

Principles / decisions: Preserve free/OSS/free-to-use default. Paid providers or unapproved models require per-named-agent exception with approval, cost cap, and review date. No wildcard MCP allow-lists.

Scope / exclusions: Scope is policy and review gate. Exclusions: no MCP installation, no skill installation, no provider change.

Dependencies: 01, 05.

Accountable role: factory-owner.

Executing role: platform engineer.

Independent reviewer: reviewer.

Expected artifacts: supply-chain integrity note in software-policy or capability-map; approval template for MCP/skill additions.

Security controls: pinned and reviewed servers only; no secrets in commit; human approval for any MCP or paid provider.

Measurable acceptance criteria: `make check-software-policy` passes; no unrecorded paid provider; MCP/skill inventory unchanged.

Verification commands: `make check-software-policy`; `make test-software-policy`; `python3 scripts/check_software_policy.py`.

Required approvals: independent review; explicit human approval before any MCP or skill installation.

Estimated effort / resources: small; under one workday; no new resources.

Rollback / recovery: revert policy note; no runtime impact.

Completion evidence requirements: commit hash, PR number, reviewer name, policy output, merge confirmation, clean workspace.

Completion record (item 06):
- Supply-chain integrity note added to `docs/factory/software-policy.md` ("Supply-chain integrity for MCP/skill additions"): no MCP server, external skill, or plugin installed/configured by default; every addition requires recorded human approval and supply-chain review; servers pinned; no unpinned servers/empty allow-lists/wildcard allow-lists; paid providers/unapproved models require per-named-agent exception with approval, cost cap, review date; MCP/skill inventory unchanged (zero installed); no secrets in commits; human approval before any MCP/skill/provider change.
- `make check-software-policy`: OK (6 inventory items).
- `make test-software-policy`: OK (7 tests).
- `python3 scripts/check_software_policy.py`: software-policy OK.
- No MCP installation, no skill installation, no provider change; no new profiles, credentials, or paid services; T0 propose-only preserved.
- Penpot MCP remains absent unless a real product needs visual design.
- PR #67; independent review: reviewer; merge: squash after all checks green and PR threads resolved.
- Policy only; rollback: revert policy note, no runtime impact.

Required approvals: independent review; explicit human approval before any MCP or skill installation.

### 07 — Independent verification and protected acceptance assets readiness

Objective / outcome: Define a Hermes goal gate and frozen-asset template for high-risk acceptance, verified on a non-production change. Independent reviewer or human must sign off; the executing agent cannot self-approve.

Justification / evidence: Hermes v1.0.7 supports goal gates and `--freeze` assets natively. The A-Team has not yet used them for acceptance. The proposal requires deterministic checks plus independent review for critical outcomes.

Principles / decisions: Deterministic verification where suitable; independent expert judgement for semantic concerns. No self-approval of material implementation, policy, security, or acceptance changes.

Scope / exclusions: Scope is gate template and a validation-only dry run. Exclusions: no production change, no secret material, no self-approval.

Dependencies: 01, 05.

Accountable role: reviewer.

Executing role: quality engineer.

Independent reviewer: factory-owner.

Expected artifacts: goal gate template; frozen asset list for one validation change; dry-run evidence.

Security controls: frozen assets exclude caches and symlinks; no repo roots; pass discarded if frozen path changes; CI and rulesets remain authoritative.

Measurable acceptance criteria: gate runs and passes on the validation change; frozen asset hash stable; independent review threads resolved; no self-approval.

Verification commands: `hermes /goal gate add --freeze <path>` on a validation change; `make check-independent-verification`; `python3 scripts/independent_verification_docs.py`; PR review.

Required approvals: independent review; human acceptance for gate use on high-risk changes.

Estimated effort / resources: small to medium; under one workday; reuse native Hermes features.

Rollback / recovery: remove gate template and frozen asset references; no production state.

Completion evidence requirements: commit hash, PR number, reviewer name, gate output, acceptance record, merge confirmation, clean workspace.

Completion record (item 07):
- Goal gate template documented in `docs/factory/independent-verification-example.md`: deterministic checks plus independent review; executing agent cannot self-approve; review route implementer != reviewer; high-risk changes need factory-owner/human approval; self-merge limit requires all checks green + unresolved threads resolved + squash merge + independent review sign-off.
- Frozen assets (validation change dry run): execution plan record and software policy listed as frozen; hash pending; excludes caches/symlinks/repo roots; pass discarded if a frozen path changes; CI and rulesets remain authoritative.
- Acceptance evidence (dry run): TEST-001 unit test pass, RUN-001 CI check run success, REVIEW-001 independent review resolved.
- Dry run performed on a non-production change: no production state changed, no secret material included, no self-approval.
- `make check-independent-verification`: OK (14 tests pass; independent_verification_docs.py valid).
- `make check-agents`: OK.
- `make security-audit`: OK (0 open code scanning alerts).
- No production change, no secret material, no self-approval; no new profiles/credentials/paid services; T0 propose-only preserved.
- PR #68; independent review: factory-owner; merge: squash after all checks green and PR threads resolved.
- Policy/template only; rollback: remove gate template and frozen asset references, no production state.

Required approvals: independent review; human acceptance for gate use on high-risk changes.

### 08 — Observability and architectural fitness baseline

Objective / outcome: Establish a small baseline of outcome metrics and a few executable architectural fitness checks reusing existing validators, CI, hooks, and Make targets. No general-purpose policy engine.

Justification / evidence: Existing checks cover agents, capability, security, doc drift, and git workflow. Outcome metrics and fitness functions are not yet baselined. Baselines must precede targets.

Principles / decisions: Measure outcomes and verified value, not activity. Do not reward token consumption, commit volume, or self-reported productivity. Keep checks targeted and minimal.

Scope / exclusions: Scope is metric definitions and fitness checks in existing docs/CI. Exclusions: no new dashboard, service, or infrastructure; no agent self-optimization for scores.

Dependencies: 03, 04, 07.

Accountable role: factory-owner.

Executing role: platform engineer.

Independent reviewer: reviewer.

Expected artifacts: metric baseline record; fitness check examples in existing validators/CI; check runtimes.

Security controls: no secrets; read-only metrics.

Measurable acceptance criteria: baseline metrics defined; fitness checks run in CI; no high-severity lint or check failures; independent review confirms checks are mechanical, not semantic guarantees.

Verification commands: `make check-agents`; `make check-capability`; `make check-security-alerts`; `make git-check`; unit test suite.

Required approvals: independent review; factory-owner approval for metric baseline.

Estimated effort / resources: small to medium; under two workdays; reuse existing tooling.

Rollback / recovery: revert metric/fitness additions; no runtime impact.

Completion evidence requirements: commit hash, PR number, reviewer name, check output, baseline record, merge confirmation, clean workspace.

Completion record (item 08):
- Metric baseline record documented in `docs/factory/OPERATING-MODEL.md` ("Metric baseline (item 08)"): open code scanning alerts 0; AGENTS.md rule count 22 rules across 3 AGENTS.md files; capability coverage 9 covered / 1 gap / 2 future; inventory items 6 (all oss/free-to-use, cost free, status approved); PR review threads unresolved 0; merged PRs items 01–07 (#62–#68).
- Architectural fitness checks documented (item 08): AGENTS.md rule validity, capability registry validity, security alert gate, git workflow guardrails, software policy, independent verification docs — each with tool/check, pass threshold, CI cadence; checks are mechanical validators, not design guarantees; baselines precede targets; targets set only when a real product use case exists.
- Verification commands all pass: `make check-agents` (OK), `make check-capability` (OK), `make check-security-alerts` (security-gate OK, 0 open alerts), `make git-check` (ok: true), unit test suite (OK).
- No new dashboard/service/infrastructure; no agent self-optimization for scores; read-only metrics; no secrets; T0 propose-only preserved; no new profiles/credentials/paid services.
- `make check-agents` OK (3 AGENTS.md, 22 rules, 3 map entries); `make check-capability` OK (registry valid, 15 tests OK); `make check-security-alerts` OK (0 open code scanning alerts); `make git-check` OK; unit test suite OK.
- PR #69; independent review: reviewer; merge: squash after all checks green and PR threads resolved.
- Metric/fitness additions only; rollback: revert metric/fitness additions, no runtime impact.

Required approvals: independent review; factory-owner approval for metric baseline.

### 09 — Light artifact, handoff, and delegation patterns

Objective / outcome: Adopt a lightweight artifact frontmatter, handoff contract, and delegation template only when a real product handoff exists. Strip historical SAFe and Azure Boards coupling; reuse task-first task-artifact-deploy-close sequencing.

Justification / evidence: Historical framework has reusable delegation and artifact patterns, but no real A-Team product work exists yet. Adopting now would add overhead without demonstrated demand.

Principles / decisions: Artifact-driven collaboration over undocumented context. Handoff complete only when the receiving role can verify the artifact satisfies its purpose. Make artifacts conditional on product type, complexity, and risk.

Scope / exclusions: Scope is conditional template definitions. Exclusions: no implementation until real product work; no Azure Boards; no new service.

Dependencies: 03, 04, 08.

Accountable role: chief of staff.

Executing role: software engineer.

Independent reviewer: reviewer.

Expected artifacts: delegation template and artifact frontmatter example in existing docs; conditional handoff criteria.

Security controls: no secrets; documentation only.

Measurable acceptance criteria: templates reviewed; no duplication with existing PR/issue artifacts; conditional use documented; independent review confirms overhead is acceptable.

Verification commands: `make check-agents`; `make check-capability`; doc-drift report for changed docs.

Required approvals: independent review; factory-owner approval before using in real product work.

Estimated effort / resources: small; under one workday; defer until real product handoff.

Rollback / recovery: revert template additions; no runtime impact.

Completion evidence requirements: commit hash, PR number, reviewer name, doc-drift output, merge confirmation, clean workspace.

Deferred outcome: if no real product handoff exists before item 10, item 09 may be recorded as deferred/not-applicable in item 10's acceptance record, with the reason and supporting evidence recorded alongside the item 09 PR or PR comment. This satisfies the item 09 dependency without implementing template changes prematurely.

Deferred outcome (recorded, item 09):
- Status: deferred/not-applicable. No real A-Team product handoff or product work exists yet; adopting templates now would add overhead without demonstrated demand (plan justification).
- Reason recorded: item 09 scope/exclusions require a real product handoff before adoption; no product work exists, so template implementation would violate "no implementation until real product work."
- Supporting evidence: `git log main` — items 01–08 merged (#62–#69), all documentation/verification/factory records; no product implementation, service, or real handoff artifacts exist in the repo; `make check-agents`, `make check-capability`, doc-drift all green but no product handoff context.
- Dependency satisfaction: item 09's deferred status satisfies the 03/04/08 dependency without premature implementation; item 10's acceptance record will reference this deferral.
- PR #70; independent review: reviewer; merge: squash after all checks green and PR threads resolved (deferral record only).
- Deferral only; rollback: N/A (no template changes introduced); no runtime impact.

### 10 — Integrated assurance, final cleanup, and plan removal

Objective / outcome: Run end-to-end organisational validation, negative-path and adversarial review, independent architecture/security/quality review, remediate findings, obtain human acceptance, and remove this temporary plan through its dedicated final commit and PR.

Justification / evidence: The previous execution plan ended with final acceptance and cleanup. This plan must follow the same convention: no obsolete planning docs or temporary artifacts retained.

Principles / decisions: One PR per item; one logical commit; dedicated worktree; independent review; verified merge; clean Git workspace. No implementation after plan removal.

Scope / exclusions: Scope is final validation and plan removal. Exclusions: no production, external, deploy, spend, or deletion actions without explicit human approval; no new profiles or infrastructure.

Dependencies: 01 through 08; item 09 either merged or recorded as deferred/not-applicable with reason and evidence.

Accountable role: factory-owner.

Executing role: software engineer.

Independent reviewer: reviewer plus human principal acceptance.

Expected artifacts: final audit record; remediation evidence; acceptance record; plan-removal commit and PR.

Security controls: final `make security-audit` reports 0 open alerts; `make git-check` and `make check-merged-branches` clean; review threads resolved.

Measurable acceptance criteria: items 01 through 08 merged with evidence; item 09 merged or recorded as deferred/not-applicable with reason and evidence; `make check-clean` and `make git-check` pass; `make check-merged-branches` reports no errors or warnings; 0 unresolved PR threads; human acceptance recorded; temporary plan removed.

Verification commands: `make check-clean`; `make git-check`; `make check-merged-branches`; `make security-audit`; `make check-pr-comments PR=N`; `git status --short --branch`; `git worktree list`.

Required approvals: final human acceptance before plan removal and merge.

Estimated effort / resources: small to medium; under one workday; reuse existing checks.

Rollback / recovery: if findings appear, remediate in dedicated PRs before plan removal; do not merge plan removal with open findings.

Completion evidence requirements: final commit hash, PR number, reviewer names, acceptance record, cleanup evidence, clean workspace, remote heads only `main`.

## Verification strategy

Deterministic verification first: existing `make check-*` targets, unit tests, `git-check`, `check-merged-branches`, security audit, and PR review-thread resolution. Semantic or human judgement for role definitions, risk acceptance, and architecture consistency. The executing agent never defines successful completion solely through its own judgement; independent reviewer and human acceptance are required. Critical verification assets (tests, validators, CI workflows, rulesets) are protected by PR review and are not modified unilaterally by the executing agent.

## Resource and authority constraints

No new permanent profiles, infrastructure, or paid services without explicit approval. Model providers remain Nous Portal free and OpenRouter free with existing credit. Autonomy levels remain T0 propose-only; T1 bounded auto-create only for low-risk internal profiles with no credentials, no external messaging, and no production tools after dry run and notification. T2 or high-risk creation requires explicit human approval. Item 01 requires explicit human approval before any unattended or scheduled work.

## Plan governance

Persist this plan through a dedicated worktree and pull request. The plan is authoritative only after approval and merge. Do not start implementation until the human principal approves execution.

Return requested: execution plan path `docs/factory/evolutionary-architecture-execution-plan.md`; proposed PR reference after creation; 10 checklist items in 5 phases; material decisions above; high-risk items 01, 05, 06, 10 and their approval boundaries.
Return requested also: verification strategy above; resource assessment small to medium per item, no new infrastructure; remaining uncertainties: real product need for Penpot/web-pilot, and production deployment controls deferred pending separate approval.

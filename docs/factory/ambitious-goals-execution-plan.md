---
status: temporary-execution-plan
owner: factory-owner
review: 2026-12-18
removal: "Delete in the item-18 final acceptance PR after recording final evidence; do not retain this plan."
---

# Ambitious goals — execution plan

This is a temporary operational checklist, not permanent architectural documentation. It is authoritative across sessions only while approved and merged. Do not implement all items in one session.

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
- Stop and document blockers rather than claiming unsupported completion.

## Baseline

Repository: clean `main` at `eab3ab8`; one worktree; no open PRs at plan time.

Runtime: Hermes Agent `v1.0.6` (`2026.9.24`, stable). `pre_llm_call` includes `reframe_hook.py`, `research_gate_hook.py`, `ambition_hook.py --reframe`, `doc_drift_hook.py`, `plain_language_hook.py`, `capability_hook.py`, and `agents_md_budget.py`. `post_llm_call` includes `reframe_compliance_hook.py`, `doc_drift_hook.py`, `plain_language_hook.py`, and `capability_hook.py observe`.

Existing capabilities: ambitious-goals skill/hook/pilot, cleanup guard, comment policy, documentation drift, code comments, capability map, software policy, SonarQube Cloud, security baseline, and Git workflow.

Baseline checks: `make check-agents`, `make check-capability`, `make test-git-workflow`, `make test-ambitious-goals`, `make check-clean`, and `make git-check` pass. Capability scan reports core capabilities covered; `web-pilot` and `production-deployment` are future. Root `AGENTS.md` is at its 100-line budget with no headroom.

No profile creation, credential, production, external, or spending work is proposed by this plan.

## Sequence and dependencies

| Phase | Items | Why this order |
|---|---|---|
| 0. Baseline and governance | 01, 02, 03 | Establish inheritance, ontology, and operating-model contracts before requirements or design work |
| 1. Requirements and design | 04, 05, 06, 07 | Requirements, specifications, product design, and architecture need explicit contracts before behavioral implementation |
| 2. Verification methods | 08, 09, 10, 11 | BDD, TDD, PDD, and independent quality gates need a shared evidence model |
| 3. Review artifacts | 12, 13 | PR artifacts and visual descriptions depend on verified changes and risk decisions |
| 4. Agent capability | 14, 15, 16 | Customization architecture enables evaluation and consolidation; capability mapping is reassessed last |
| 5. End-to-end validation | 17, 18 | A representative pilot validates the factory; final acceptance and cleanup follow |

## Checklist

- [x] **01 — Agent Baseline:** Verify and establish consistent inheritance and enforcement of baseline behavior, instructions, quality hooks, and governance across existing and newly created Hermes profiles.
  - Acceptance: inheritance/loader behavior tested per working directory; required hooks active and allowlisted; no unsupported profile assumptions.
  - Evidence: runtime inspection, hook tests, `make check-agents`, loader tests, PR review.
    - `scripts/repo_context.py` + `scripts/test_repo_context.py` verify root-plus-applicable-child loading per working directory (`make repo-context`, `make check-agents`).
    - `scripts/profile_hooks.py` + `scripts/test_profile_hooks.py` sync default hooks to six specialist profiles with backups, allowlist merge, per-profile doctor verification, and rollback (`make profile-hooks-dry-run/apply/rollback`).
    - `make check-agents` passes (3 AGENTS.md files, 22 rules, 3 map entries).
    - `hermes -p <profile> hooks doctor` is clean for default, architect, cos, factory-owner, platform, reviewer, swe: 21 allowlisted hooks each, no mtime drift, smoke tests valid.
    - PR review evidence: PR #37 merged at `279ccc9`, PR #38 merged at `ce71d26`; independent validation subagent `deleg_53dc4bf2` returned conditional only because PR review was missing — this PR closes that gap with recorded merged-PR references.
    - Read-only audit made no code changes after implementation.
  - Dependency: none. Gate: implementation, not approval.

- [x] **02 — Ontology:** Evaluate and establish an appropriate machine-interpretable ontology extending the existing DDD-lite foundation, Ubiquitous Language, bounded contexts, and canonical registers without unnecessary semantic infrastructure.
  - Acceptance: ontology scope and gaps defined; existing registers reconciled; no speculative domain modeling; schema/validity tests if adopted.
  - Evidence: register diff, ontology decision record, validation tests, review.
    - `docs/factory/adr/0004-domain-ontology-scope.md` adopts `docs/domain/glossary.yaml` as the `factory-operations` ontology, `docs/domain/context-map.md` as the bounded-context relationship layer, and keeps `docs/factory/language.yaml` separate; it records no product terms/model notes, no ontology engine, and no speculative domain modeling.
    - `scripts/test_ontology.py` + `scripts/domain_test_common.py` cover unique IDs/names, resolved relationships, allowed statuses, known contexts, and factory-operations-only scope; `make test-ontology` passes 5/5 and `make check-domain` passes 6/6 domain register tests plus ontology tests.
    - PR #40 checks are green, including SonarCloud, CodeQL, security-gate, domain-check, and capability-check.
    - Independent validation subagent `deleg_717b7328` returned pass on implementation commit `837bdd4`; final scope-enforcement commit `75ac296` was re-run locally and CI is green on the final head (SonarCloud, CodeQL, security-gate, domain-check, capability-check).
    - Codex review thread resolved; human review/merge approval: user, 2026-12-18.
  - Dependency: 01. Gate: low-risk unless it changes canonical semantics; human review required.

- [x] **03 — Operating Model & Artifact Contracts:** Refine the Software Delivery Operating Model to define mandatory and conditional artifacts, versioned templates, schemas, ownership, authoritative sources, handover contracts, lifecycle transitions, entry and exit criteria, and end-to-end traceability with minimal administrative overhead.
  - Acceptance: artifact matrix and lifecycle transitions explicit; ownership and authoritative sources clear; templates/schemas versioned; overhead measured; existing capabilities reused.
  - Evidence: updated operating model, templates/schemas, traceability fixture, review.
    - `docs/factory/OPERATING-MODEL.md` now has an artifact matrix, lifecycle transitions/handovers, authoritative sources/ownership, versioning/traceability rules, and administrative-overhead guardrails.
    - `docs/products/BRIEF-TEMPLATE.md` adds numbered acceptance criteria (`AC-001`, ...) and evidence IDs (`TEST-001`, `REVIEW-001`, `OBS-001`, `RUN-001`) with a traceability example.
    - `docs/factory/README.md` and `docs/factory/docs-manifest.json` are updated; `make check-agents`, `make check-capability`, `make check-domain`, `make lint-files`, `make text-lint`, and `make test-communication` pass.
    - PR #41 checks are green, including SonarCloud, CodeQL, security-gate, domain-check, capability-check, and agents-md.
    - Independent validation subagent `deleg_cb088b14` returned pass; the diff is docs-only with no product-specific changes or new infrastructure.
    - Human review/merge approval: user, 2026-12-18.
  - Dependency: 01, 02. Gate: human review for operating-model change.

- [x] **04 — Requirements Engineering:** Establish a Requirements Engineering capability based on recognized standards and methodologies, including ISO/IEC/IEEE 29148 and IREB where applicable, with standardized Markdown templates for uniquely identifiable, unambiguous, testable, and traceable functional and non-functional requirements.
  - Acceptance: templates and trace links defined; requirements can be checked for uniqueness, ambiguity, testability, and traceability; standards use documented and scoped.
  - Evidence: templates, examples, lint/validator if adopted, review.
    - `docs/factory/REQUIREMENTS.md` scopes ISO/IEC/IEEE 29148:2018 and IREB CPRE Foundation Level as documented references, explicitly without full-clause or certification claims, and defines lifecycle, quality rules, traceability, validation, and overhead/reuse.
    - `docs/factory/requirements-template.md` defines the nine-column requirements table plus acceptance/traceability table and a fill-placeholders note; `docs/factory/requirements-example.md` is a valid three-row fixture.
    - `scripts/requirements.py` + `scripts/test_requirements.py` enforce unique IDs, strict three-digit AC/evidence IDs, type/ID-prefix match, required fields, allowed statuses/ambiguity/testability, evidence patterns, and escaped Markdown pipes; 8 tests pass locally.
    - `make test-requirements` (8 tests), `make check-requirements`, `make lint-files`, `make text-lint`, `make test-communication` (14 tests), `make check-agents`, `make check-capability`, `make check-domain`, `make test-doc-drift`, and `make check-pr-comments PR=42` pass locally.
    - PR #42 checks are green on `38afc36`, including requirements-check (x2), SonarCloud, CodeQL (x2), security-gate, domain-check (x2), capability-check (x2), agents-md, doc-drift, git-workflow, software-policy, communication-check (x2), code-comments, and GitGuardian.
    - Independent validation subagent `deleg_10e66cd1` returned pass on `38afc36` with no blockers; residual non-blocking nits are limited PR-body/test coverage details, documented there.
    - Codex review thread resolved; human review/merge approval: user, 2026-12-19.
  - Dependency: 03. Gate: low-risk unless template/process changes are mandatory.

- [x] **05 — Spec-Driven Development (SDD):** Operationalize specification-before-code through versioned, authoritative specifications that drive planning, implementation, verification, acceptance, and change management.
  - Acceptance: authoritative spec source defined; change flow and acceptance mapping explicit; templates/examples tested; no parallel spec sources.
  - Evidence: spec template, workflow test/example, traceability check, review.
    - `docs/factory/SPEC-DRIVEN-PROCESS.md` defines the authoritative spec source, versioned `name@version` rules, change flow, acceptance mapping, no-parallel-source rule, overhead/reuse, and validation.
    - `docs/factory/spec-template.md` and `docs/factory/spec-example.md` provide the versioned template and valid fixture; the template is marked invalid until placeholders are filled.
    - `scripts/spec_docs.py` + `scripts/test_spec_docs.py` validate version/status/owner/source/requirements/acceptance fields, bidirectional requirement/acceptance coverage, acceptance-mapping rows, strict real `YYYY-MM-DD` change-history dates, and non-empty change/reason fields; 15 tests pass, including a filled-template check.
    - `make test-spec` (15 tests), `make check-spec`, `make lint-files`, `make text-lint`, `make test-communication` (14 tests), `make check-agents`, `make check-capability`, `make check-domain`, and `make check-pr-comments PR=43` (0 unresolved) pass locally.
    - PR #43 checks are green on `70531c8`, including spec-check (x2), requirements-check, domain-check, capability-check, agents-md, doc-drift, git-workflow, software-policy, SonarCloud, CodeQL, security-gate, and GitGuardian.
    - Independent validation subagent `deleg_1cd4adf7` returned pass on `70531c8` with no gaps; a non-blocking observation noted that a partially filled template can pass the structural validator, consistent with the existing requirements-template pattern and not an item gap.
    - Codex review threads resolved; human review/merge approval: user, 2026-12-19.
  - Dependency: 04. Gate: human review for workflow change.

- [x] **06 — Product Engineering & Product Design:** Establish Product Engineering as a capability, including product discovery, UX design, mobile-first responsive design, accessibility, design systems, and Penpot via MCP. Determine through capability mapping whether existing profiles can cover these responsibilities or whether a specialized profile is justified. Validate the design-to-implementation workflow and traceability between requirements, designs, implementation, and acceptance evidence.
  - Acceptance: capability mapping decides reuse vs specialized profile; design/implementation workflow tested; accessibility and responsive checks defined; traceability demonstrated; no unnecessary profile creation.
  - Evidence: capability decision, design/implementation pilot, accessibility/responsive checks, review.
    - `docs/factory/PRODUCT-ENGINEERING.md` establishes `product-engineering` as a gap for Penpot via MCP only, reuses `profile:architect`, `profile:swe`, `profile:reviewer`, and `skill:ddd-modeling`, and documents the design-to-implementation workflow, WCAG 2.2 AA accessibility/responsive checks, traceability, and validation.
    - `docs/factory/product-engineering-example.md` provides a valid design/implementation/acceptance fixture with bidirectional traceability and a 5-column checklist (`Reason` required for `not-applicable`).
    - `scripts/product_engineering_docs.py` + `scripts/test_product_engineering_docs.py` validate metadata, strict version/status, bidirectional traceability, real IDs, checklist evidence against declared evidence, and `not-applicable` requiring a Reason; 15 tests pass. `scripts/table_docs.py` is shared with `scripts/spec_docs.py`.
    - `make check-product-engineering`, `make check-spec`, `make test-spec`, `make check-capability`, `make lint-files`, `make text-lint`, `make test-communication` (14 tests), `make check-agents`, and `make check-pr-comments PR=44` (0 unresolved) pass locally.
    - PR #44 checks are green on `d2b969e`, including product-engineering-check (x2), spec-check, capability-check, communication-check, agents-md, doc-drift, domain-check, requirements-check, git-workflow, software-policy, security-gate, SonarCloud, CodeQL, GitGuardian, and CodeQL/Analyze.
    - Independent validation subagent `deleg_d5ba3ceb` returned conditional with G1/G2/G3; all were fixed at `d2b969e` and revalidated locally. Codex threads resolved with fix links; human review/merge approval: user, 2026-12-19.
  - Dependency: 04, 05. Gate: T0 propose-only; no profile creation without approval.

- [x] **07 — Architecture & Design Governance:** Establish systematic derivation, maintenance, traceability, and verification of architectural principles, ADRs, domain models, technical contracts, quality attributes, and architectural fitness functions.
  - Acceptance: derivation and traceability rules defined; ADR/domain/contract templates; fitness functions and verification checks; no redundant architecture sources.
  - Evidence: PR #45 merged at `8c796aa05976f80771a9659421134f773991aadf`; architecture governance doc, ADR/contract templates, fitness functions, bidirectional traceability/undeclared-ID checks; 10 tests; CI green; review/merge approval recorded.
  - Dependency: 02, 03, 05. Gate: human review for architecture changes.

- [x] **08 — Behavior-Driven Development (BDD):** Integrate BDD through executable behavioral specifications and acceptance scenarios traceable to approved requirements.
  - Acceptance: scenario format and executable linkage defined; scenarios traceable to requirements; examples/tests pass; no speculative tooling.
  - Evidence: PR #46 merged at `bfadef2fd7d7c7feffe1795f53423e66bd191ea3`; `docs/factory/BDD.md`, `docs/factory/bdd-example.md`, `scripts/bdd_docs.py` + `scripts/test_bdd_docs.py` (9 tests), `bdd-check` workflow; CI green; 0 unresolved review threads.
  - Dependency: 04, 05. Gate: low-risk unless existing test tooling is replaced.

- [x] **09 — Test-Driven Development (TDD):** Integrate TDD and establish an appropriate automated testing strategy covering unit, integration, contract, system, end-to-end, and regression testing.
  - Acceptance: TDD loop and test tiers defined; CI strategy covers unit/integration/contract/system/e2e/regression; flaky/performance risks addressed; no unnecessary infrastructure.
  - Evidence: PR #47 merged at `e8eb01ffa5ea8f12267d405513adeb9955b6790d`; TDD loop/test-tier docs, CI/test-run evidence, examples; 10 tests; `TIER_RE` case-sensitivity fix; CI green; review/merge approval recorded.
  - Dependency: 03, 05, 08. Gate: platform/infrastructure changes need explicit approval.

- [x] **10 — Proof-Driven Development (PDD):** Evaluate and integrate formal specifications, formal verification, and machine-verifiable correctness proofs where they provide demonstrable value alongside SDD, BDD, and TDD.
  - Acceptance: PDD value/trigger criteria defined; formal methods scoped to tractable problems; counterexamples/proofs machine-verifiable; no unproven claims.
  - Evidence: PR #48 merged at `d03f875cd5135635c702b01b0cc62024cd20f36a`; PDD evaluation scoping/trigger criteria, proof/property test where applicable, review; 9 tests; CI green; review/merge approval recorded.
  - Dependency: 09. Gate: human review if formal tooling or proof obligations are added.

- [x] **11 — Independent Verification & Quality Gates:** Establish independent verification, separation of implementation and acceptance responsibilities, risk-based quality gates, security, accessibility, performance, and auditable acceptance evidence.
  - Acceptance: independent review route defined; self-merge limits explicit; quality gates risk-based; acceptance evidence machine-verifiable/auditable; security/accessibility/performance checks defined.
  - Evidence: PR #49 merged at `4c0d82d0f65f0aa2e7646cbd1967204d1b05ae53`; gate matrix, evidence schema, review test, CI/check evidence; 11 tests; independent verification route and self-merge limits; CI green; review/merge approval recorded.
  - Dependency: 09, 10. Gate: human review for policy/control changes.

- [x] **12 — Pull Request Artifacts:** Evaluate and integrate native GitHub Pull Request Artifacts and existing CI capabilities to generate relevant visual evidence, architecture diagrams, screenshots, before-and-after comparisons, visual diffs, and verification results.
  - Acceptance: artifact sources and lifecycle defined; CI generation tested; privacy/security constraints explicit; native GitHub PR Artifacts used instead of CI logs only; no screenshots/visual diffs by default.
  - Evidence: PR #53 native artifact `item-12-verification` (number 1, commit f8cd0ce284aaf43f40ddb0a62d61e13fc9b3f982), `make check-pr-artifacts` 18 tests OK, `gh pr-artifact list/view` audit trail, privacy check, review.
  - Dependency: 11. Gate: high-risk if screenshots/artifacts expose sensitive data; explicit approval required.

- [x] **13 — Visual Pull Request Descriptions:** Establish concise, accessible, visual-first PR descriptions that minimize human review effort while clearly communicating purpose, change impact, blast radius, risk, validation status, residual risks, and rollback options.
  - Acceptance: template and accessibility checks defined; visual impact and risk decisions explicit; existing compliance checklist not replaced without evidence.
  - Evidence: template, example PR, lint/review evidence, review.
  - Dependency: 11, 12. Gate: low-risk unless PR policy is mandatory.

- [x] **14 — Agent Customization Architecture:** Establish a coherent architecture for structuring, versioning, governing, discovering, composing, and distributing agent customizations, prioritizing interoperability, progressive disclosure, context efficiency, usability, maintainability, and extensibility.
  - Acceptance: architecture and versioning model defined; discovery/composition rules explicit; manifests/validators; migration path if needed; no duplicate customizations.
  - Evidence: architecture doc, manifest/validator, migration test, review. `make check-agent-customization` 10/10; validator enforces per-row semver/status/type, duplicate IDs, duplicate (type,name), missing migration path; PR #52 CI green; `make check-pr-comments PR=52` 0 unresolved; no new profile/skill/hook/instruction/tool/workflow.
  - Dependency: 01. Gate: human review for customization architecture change.

- [x] **15 — Agent Evaluation & Continuous Improvement:** Establish continuous analysis, evaluation, benchmarking, regression testing, and evidence-based improvement of profiles, skills, hooks, instructions, tools, and workflows, including detection of gaps, redundancies, conflicts, dependencies, and configuration drift.
  - Acceptance: evaluation/regression plan and metrics defined; drift/conflict detection tested; evidence retained; no claim of effectiveness from presence alone.
  - Evidence: `make check-agent-evaluation` (8 tests), `make check-capability`, `make doc-drift`, sample report, review. Validator enforces metadata/version/status, required non-empty sections, sample report existence; no new profile/skill/hook/instruction/tool/workflow.
  - Dependency: 14. Gate: human review for evaluation scope or runtime changes.

- [x] **16 — Capability Mapping & Consolidation:** Reassess the complete capability registry against the resulting architecture and actual runtime configuration, verify demonstrable coverage, eliminate unnecessary duplication, and identify justified remaining capability gaps.
  - Acceptance: registry/runtime reconciliation complete; generated map fresh; duplicates removed only with evidence; remaining gaps justified; no profile creation outside T0/T1/T2 policy.
  - Evidence: `make check-capability` valid; `docs/factory/capability-map.md` regenerated from `capability_map.py scan`; `capability-map.yaml` decisions justify agent-evaluation coverage, product-engineering gap, web-pilot future gap, and production-deployment blocked-high-risk; no duplicate customizations; no profile created.
  - Dependency: 14, 15. Gate: human review for consolidation/creation.

- [x] **17 — End-to-End Factory Validation:** Validate the complete software factory through a representative, minimal end-to-end pilot covering intake, requirements, specifications, design, implementation, verification, artifact handovers, release, operations, human acceptance, and continuous improvement.
  - Acceptance: one minimal pilot scenario; each stage has acceptance evidence; traceability complete; cost/elapsed time measured; gaps and regressions documented; independent review; no production/external/deploy/spend actions without approval.
  - Evidence: pilot protocol/results, evidence bundle, cost/time record, independent subagent validation PASS on PR #56 head f73d02e; CI green; review threads resolved.
  - Dependency: 03–16. Gate: explicit approval for any production, external, deploy, spend, or deletion action.

- [ ] **18 — Final Acceptance & Cleanup:** Independently verify completion of the entire execution plan, reconcile all evidence, validate architectural consistency, confirm that no unresolved gaps or regressions remain, and obtain final human acceptance.
  - Acceptance: all items merged with evidence; architectural consistency checked; no unresolved gaps/regressions; final human acceptance recorded; durable knowledge preserved in canonical artifacts; this temporary plan removed through its dedicated final commit and PR; final PR records final acceptance evidence and references; no obsolete planning docs, migration code, redundant instructions, or temporary artifacts.
  - Evidence: final audit, artifact index, acceptance record, cleanup evidence, review.
  - Dependency: 17. Gate: final human acceptance; plan removal is its own dedicated PR.

## Known findings to verify

- Drift between the canonical YAML capability registry and its generated Markdown representation.
- Inconsistency between independent verification requirements and permitted self-review/self-merge behavior.
- PR template emphasizing compliance checklists rather than visual impact analysis and risk-based decision support.

## Cross-cutting requirements

- Reuse before creation.
- Open standards and interoperability.
- DDD and Ubiquitous Language.
- End-to-end traceability.
- Single authoritative source per information artifact.
- Progressive disclosure and token efficiency.
- Least privilege and human governance.
- Existing software and model cost policies.
- Trunk-based development and existing Git workflow.
- Independent, reproducible, machine-verifiable evidence.
- Minimal administrative overhead.
- No speculative product-domain modeling.
- No unnecessary dependencies or infrastructure.

Distinguish documented, configured, implemented, tested, and demonstrably effective capabilities. Do not equate the presence of a customization with evidence of its effectiveness. Where an existing capability already satisfies acceptance criteria, prefer verification and consolidation over unnecessary implementation.

## Completion and cleanup

After final acceptance, remove this temporary execution plan through its dedicated final commit and PR. Record final acceptance evidence and references to completed work in that PR so the execution history remains auditable.

Do not retain obsolete planning documents, migration code, redundant instructions, or temporary artifacts.
.PHONY: check-agents test-agents-md new-context budget check-root-proposal test-agents-budget test-repo-context repo-context check-profile-hooks check-pr-comments test-pr-comments install-agents-hooks install-git-hooks doc-drift doc-drift-json test-doc-drift text-lint test-text-lint test-plain-language-hook test-communication test-research-gate test-ambitious-goals test-comment-policy lint-files check-comment-policy domain-docs domain-check test-domain-docs test-ontology check-domain test-requirements check-requirements test-spec check-spec test-product-engineering check-product-engineering capability-check test-capability check-capability software-policy test-software-policy git-check git-check-pr git-start test-git-workflow clean-worktrees check-clean secure-audit security-audit test-security-alerts check-security-alerts

OWNER ?= factory-owner
REPO ?= sjefsharp/the-a-team
SCRIPT_DIR := $(dir $(abspath $(lastword $(MAKEFILE_LIST))))
export NAME SCOPE OWNS PUBLISHES CONSUMES OWNER

check-agents: test-agents-md test-agents-budget test-repo-context
	python3 scripts/check_agents_md.py --repo .

test-agents-md:
	python3 -m py_compile scripts/new_agent_context.py
	python3 -m unittest discover -s scripts -p 'test_agents_md.py' -v

test-repo-context:
	python3 -m py_compile scripts/repo_context.py
	python3 -m unittest discover -s scripts -p 'test_repo_context.py' -v

check-profile-hooks: test-profile-hooks
	python3 -m py_compile scripts/profile_hooks.py

test-profile-hooks:
	python3 -m py_compile scripts/profile_hooks.py
	python3 -m unittest discover -s scripts -p 'test_profile_hooks.py' -v

profile-hooks-dry-run:
	python3 scripts/profile_hooks.py

profile-hooks-apply:
	python3 scripts/profile_hooks.py --apply

profile-hooks-rollback:
	python3 scripts/profile_hooks.py --rollback

repo-context:
	python3 $(SCRIPT_DIR)scripts/repo_context.py --cwd $(CURDIR)

new-context:
	@test -n "$$NAME" && test -n "$$SCOPE" && test -n "$$OWNS" && test -n "$$PUBLISHES" && test -n "$$CONSUMES" || (echo "Usage: make new-context NAME=<kebab-case> SCOPE='<path/glob>' OWNS='<responsibilities>' PUBLISHES='<contracts>' CONSUMES='<external contracts>'" >&2; exit 2)
	python3 scripts/new_agent_context.py --name "$$NAME" --scope "$$SCOPE" --owner "$$OWNER" --owns "$$OWNS" --publishes "$$PUBLISHES" --consumes "$$CONSUMES"

budget:
	python3 scripts/agents_budget.py --repo . $(if $(JSON),--json)

check-root-proposal:
	@test -n "$(PROPOSED)" || (echo "Usage: make check-root-proposal PROPOSED=<path-to-AGENTS.md>" >&2; exit 2)
	python3 scripts/validate_root_proposal.py --repo . --proposed "$(PROPOSED)" $(if $(JSON),--json)

test-agents-budget:
	python3 -m py_compile scripts/agents_budget.py scripts/validate_root_proposal.py scripts/agents_md_rules.py
	python3 -m unittest discover -s scripts -p 'test_agents_budget.py' -v
	python3 -m unittest discover -s scripts -p 'test_validate_root_proposal.py' -v
	python3 -m unittest discover -s scripts -p 'test_agents_md_budget_hook.py' -v

check-pr-comments:
	@test -n "$(PR)" || (echo "Usage: make check-pr-comments PR=<number>" >&2; exit 2)
	python3 scripts/check_pr_comments.py --repo "$(REPO)" --pr "$(PR)"

test-pr-comments:
	python3 -m py_compile scripts/check_pr_comments.py
	python3 -m unittest discover -s scripts -p 'test_check_pr_comments.py' -v

install-agents-hooks:
	git config core.hooksPath .githooks

install-git-hooks:
	git config core.hooksPath .githooks

git-check:
	python3 scripts/git_workflow.py check --repo .
	python3 scripts/branch_hygiene.py local

git-check-pr:
	python3 scripts/git_workflow.py check-pr --repo .

test-git-workflow:
	python3 -m unittest discover -s scripts -p 'test_git_workflow.py' -v

test-branch-hygiene:
	python3 -m unittest discover -s scripts -p 'test_branch_hygiene.py' -v

check-merged-branches:
	python3 scripts/branch_hygiene.py remote --all

git-start:
	@test -n "$(BRANCH)" || (echo "BRANCH is required, e.g. make git-start BRANCH=feat/git-workflow" >&2; exit 2)
	python3 scripts/git_workflow.py start --repo . --branch "$(BRANCH)" --apply

clean-worktrees:
	python3 scripts/cleanup_worktrees.py --repo . --apply

check-clean:
	python3 scripts/cleanup_worktrees.py --repo .

secure-audit:
	gh secure status --repo sjefsharp/the-a-team

security-audit:
	python3 scripts/check_security_alerts.py audit --repo sjefsharp/the-a-team

test-security-alerts:
	python3 -m unittest discover -s scripts -p 'test_security_alerts.py' -v

check-security-alerts: test-security-alerts
	python3 scripts/check_security_alerts.py check --repo sjefsharp/the-a-team --branch main

doc-drift:
	python3 scripts/doc_drift.py --repo . --scope worktree --format md

doc-drift-json:
	python3 scripts/doc_drift.py --repo . --scope worktree --format json

test-doc-drift:
	python3 -m unittest discover -s scripts -p 'test_doc_drift.py' -v

text-lint:
	python3 scripts/text_lint.py --file docs/factory/communication.md --format md

test-text-lint:
	python3 -m unittest discover -s scripts -p 'test_text_lint.py' -v

test-plain-language-hook:
	python3 -m unittest discover -s scripts -p 'test_plain_language_hook.py' -v

test-communication: test-text-lint test-plain-language-hook

test-research-gate:
	python3 -m py_compile hooks/research_gate_hook.py scripts/research_eval.py scripts/context7_probe.py scripts/test_research_gate.py
	python3 -m unittest discover -s scripts -p 'test_research_gate.py' -v

test-ambitious-goals:
	python3 -m py_compile hooks/ambition_hook.py scripts/test_ambition_hook.py scripts/ambition_pilot.py
	python3 -m unittest discover -s scripts -p 'test_ambition_hook.py' -v
	python3 scripts/ambition_pilot.py

test-comment-policy:
	python3 -m py_compile scripts/comment_policy.py scripts/lint_changed.py hooks/comment_policy_hook.py scripts/test_comment_policy.py scripts/test_lint_changed.py scripts/test_comment_hook.py
	python3 -m unittest discover -s scripts -p 'test_comment_policy.py' -v
	python3 -m unittest discover -s scripts -p 'test_lint_changed.py' -v
	python3 -m unittest discover -s scripts -p 'test_comment_hook.py' -v

lint-files:
	python3 scripts/lint_changed.py --base origin/main

check-comment-policy:
	python3 scripts/lint_changed.py --base origin/main

domain-docs:
	python3 scripts/domain_docs.py generate --repo .

domain-check:
	python3 scripts/domain_docs.py validate --repo .

test-domain-docs:
	python3 -m unittest discover -s scripts -p 'test_domain_docs.py' -v

test-ontology:
	python3 -m py_compile scripts/test_ontology.py
	python3 -m unittest discover -s scripts -p 'test_ontology.py' -v

check-domain: domain-check test-domain-docs test-ontology

test-requirements:
	python3 -m py_compile scripts/requirements.py scripts/test_requirements.py
	python3 -m unittest discover -s scripts -p 'test_requirements.py' -v

check-requirements: test-requirements
	python3 scripts/requirements.py

test-spec:
	python3 -m py_compile scripts/spec_docs.py scripts/test_spec_docs.py
	python3 -m unittest discover -s scripts -p 'test_spec_docs.py' -v

check-spec: test-spec
	python3 scripts/spec_docs.py

test-product-engineering:
	python3 -m py_compile scripts/product_engineering_docs.py scripts/test_product_engineering_docs.py
	python3 -m unittest discover -s scripts -p 'test_product_engineering_docs.py' -v

check-product-engineering: test-product-engineering
	python3 scripts/product_engineering_docs.py

test-architecture-governance:
	python3 -m py_compile scripts/architecture_governance_docs.py scripts/test_architecture_governance_docs.py
	python3 -m unittest discover -s scripts -p 'test_architecture_governance_docs.py' -v

check-architecture-governance: test-architecture-governance
	python3 scripts/architecture_governance_docs.py

test-bdd:
	python3 -m py_compile scripts/bdd_docs.py scripts/test_bdd_docs.py
	python3 -m unittest discover -s scripts -p 'test_bdd_docs.py' -v

check-bdd: test-bdd
	python3 scripts/bdd_docs.py

test-tdd:
	python3 -m py_compile scripts/tdd_docs.py scripts/test_tdd_docs.py
	python3 -m unittest discover -s scripts -p 'test_tdd_docs.py' -v

check-tdd: test-tdd
	python3 scripts/tdd_docs.py

test-pdd:
	python3 -m py_compile scripts/pdd_docs.py scripts/test_pdd_docs.py
	python3 -m unittest discover -s scripts -p 'test_pdd_docs.py' -v

check-pdd: test-pdd
	python3 scripts/pdd_docs.py

test-independent-verification:
	python3 -m py_compile scripts/independent_verification_docs.py scripts/test_independent_verification_docs.py
	python3 -m unittest discover -s scripts -p 'test_independent_verification_docs.py' -v

check-independent-verification: test-independent-verification
	python3 scripts/independent_verification_docs.py

test-pr-artifacts:
	python3 -m py_compile scripts/pr_artifacts_docs.py scripts/test_pr_artifacts_docs.py
	python3 -m unittest discover -s scripts -p 'test_pr_artifacts_docs.py' -v

check-pr-artifacts: test-pr-artifacts test-pr-artifact-publish
	python3 scripts/pr_artifacts_docs.py

test-pr-artifact-publish:
	python3 -m py_compile scripts/pr_artifact_publish.py scripts/test_pr_artifact_publish.py
	python3 -m unittest discover -s scripts -p 'test_pr_artifact_publish.py' -v

check-pr-artifact-publish: test-pr-artifact-publish

publish-pr-artifact:
	gh extension list | grep -q '^gh pr-artifact	' || { echo "Install: gh extension install github/gh-pr-artifact" >&2; exit 1; }
	gh pr-artifact publish "$(PR_URL)" --name "$(ARTIFACT_NAME)" --body-file "$(BODY_FILE)" $(ATTACH_ARGS) $(COMMIT_ARGS)

test-pr-descriptions:
	python3 -m py_compile scripts/pr_descriptions_docs.py scripts/test_pr_descriptions_docs.py
	python3 -m unittest discover -s scripts -p 'test_pr_descriptions_docs.py' -v

check-pr-descriptions: test-pr-descriptions
	python3 scripts/pr_descriptions_docs.py

test-agent-customization:
	python3 -m py_compile scripts/agent_customization_docs.py scripts/test_agent_customization_docs.py
	python3 -m unittest discover -s scripts -p 'test_agent_customization_docs.py' -v

check-agent-customization: test-agent-customization
	python3 scripts/agent_customization_docs.py

test-agent-evaluation:
	python3 -m py_compile scripts/agent_evaluation_docs.py scripts/test_agent_evaluation_docs.py
	python3 -m unittest discover -s scripts -p 'test_agent_evaluation_docs.py' -v

check-agent-evaluation: test-agent-evaluation
	python3 scripts/agent_evaluation_docs.py
	make check-capability
	make doc-drift

capability-check:
	python3 scripts/capability_map.py validate --repo .
	python3 scripts/capability_map.py scan --repo . --offline --format md

test-capability:
	python3 -m unittest discover -s scripts -p 'test_capability_*.py' -v

check-capability: capability-check test-capability

check-software-policy:
	python3 scripts/check_software_policy.py --repo .

test-software-policy:
	python3 -m unittest discover -s scripts -p 'test_software_policy.py' -v

test-end-to-end-pilot:
	python3 -m py_compile scripts/end_to_end_pilot.py scripts/test_end_to_end_pilot.py
	python3 -m unittest discover -s scripts -p 'test_end_to_end_pilot.py' -v

check-end-to-end-pilot: test-end-to-end-pilot
	python3 scripts/end_to_end_pilot.py

end-to-end-pilot: check-end-to-end-pilot
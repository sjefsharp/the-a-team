.PHONY: check-agents test-agents-md new-context check-pr-comments test-pr-comments install-agents-hooks install-git-hooks doc-drift doc-drift-json test-doc-drift text-lint test-text-lint test-plain-language-hook test-communication domain-docs domain-check test-domain-docs check-domain capability-check test-capability check-capability software-policy test-software-policy git-check git-check-pr git-start test-git-workflow secure-audit security-audit test-security-alerts check-security-alerts

OWNER ?= factory-owner
REPO ?= sjefsharp/the-a-team
export NAME SCOPE OWNS PUBLISHES CONSUMES OWNER

check-agents: test-agents-md
	python3 scripts/check_agents_md.py --repo .

test-agents-md:
	python3 -m py_compile scripts/new_agent_context.py
	python3 -m unittest discover -s scripts -p 'test_agents_md.py' -v

new-context:
	@test -n "$$NAME" && test -n "$$SCOPE" && test -n "$$OWNS" && test -n "$$PUBLISHES" && test -n "$$CONSUMES" || (echo "Usage: make new-context NAME=<kebab-case> SCOPE='<path/glob>' OWNS='<responsibilities>' PUBLISHES='<contracts>' CONSUMES='<external contracts>'" >&2; exit 2)
	python3 scripts/new_agent_context.py --name "$$NAME" --scope "$$SCOPE" --owner "$$OWNER" --owns "$$OWNS" --publishes "$$PUBLISHES" --consumes "$$CONSUMES"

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

git-check-pr:
	python3 scripts/git_workflow.py check-pr --repo .

test-git-workflow:
	python3 -m unittest discover -s scripts -p 'test_git_workflow.py' -v

git-start:
	@test -n "$(BRANCH)" || (echo "BRANCH is required, e.g. make git-start BRANCH=feat/git-workflow" >&2; exit 2)
	python3 scripts/git_workflow.py start --repo . --branch "$(BRANCH)" --apply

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

domain-docs:
	python3 scripts/domain_docs.py generate --repo .

domain-check:
	python3 scripts/domain_docs.py validate --repo .

test-domain-docs:
	python3 -m unittest discover -s scripts -p 'test_domain_docs.py' -v

check-domain: domain-check test-domain-docs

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
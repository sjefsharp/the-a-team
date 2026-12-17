.PHONY: check-agents install-agents-hooks doc-drift doc-drift-json test-doc-drift text-lint test-text-lint test-plain-language-hook test-communication domain-docs domain-check test-domain-docs check-domain capability-check test-capability check-capability

check-agents:
	python3 scripts/check_agents_md.py --repo .

install-agents-hooks:
	git config core.hooksPath .githooks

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
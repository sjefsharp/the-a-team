.PHONY: check-agents install-agents-hooks doc-drift doc-drift-json test-doc-drift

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
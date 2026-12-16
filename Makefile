.PHONY: check-agents install-agents-hooks

check-agents:
	python3 scripts/check_agents_md.py --repo .

install-agents-hooks:
	git config core.hooksPath .githooks
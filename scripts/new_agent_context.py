#!/usr/bin/env python3
"""Scaffold a bounded-context agent card and reconcile its indexes."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path

NAME_RE = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$")
TEMPLATE = Path("docs/agents/contexts/_template.md")


def render_card(name: str, scope: str, owner: str, owns: str, publishes: str, consumes: str) -> str:
    text = TEMPLATE.read_text(encoding="utf-8")
    replacements = {
        "<context>": name,
        "<owner>": owner,
        "<path/glob>": scope,
        "<core responsibilities>": owns,
        "<contracts/interfaces/artifacts>": publishes,
        "<external contracts/artifacts>": consumes,
        "<relevant spec/ADR/runbook>": "docs/factory/README.md",
        "<invariant the agent must not violate>": f"Keep changes inside the {name} boundary; cross-boundary changes require review.",
        "<silent failure or expensive mistake>": f"Do not merge {name} changes across contexts by default.",
        "<cross-boundary rule>": "Stop at the boundary and name the published interface, reviewer, and approval path.",
        "<narrow test/check>": "make check-agents",
        "<risk gate/approval>": "human review for high-risk changes",
    }
    for placeholder, value in replacements.items():
        text = text.replace(placeholder, value)
    leftovers = sorted(set(re.findall(r"<[^>\n]+>", text)))
    if leftovers:
        raise SystemExit(f"unreplaced placeholders in card: {', '.join(leftovers)}")
    return text


def insert_manifest_entry(repo: Path, entry: Mapping[str, object]) -> None:
    path = repo / "docs/factory/docs-manifest.json"
    text = path.read_text(encoding="utf-8")
    needle = "\n  ]\n}"
    if not text.endswith(needle):
        raise SystemExit("docs-manifest.json has an unexpected ending; refusing to edit")
    block = "\n".join("    " + line for line in json.dumps(entry, indent=2).splitlines())
    replacement = ",\n" + block + "\n  ]\n}"
    candidate = text[:-len(needle)] + replacement
    json.loads(candidate)  # validate before writing; never leave a partial manifest
    path.write_text(candidate, encoding="utf-8")
    json.loads(path.read_text(encoding="utf-8"))


def update_indexes(
    repo: Path,
    name: str,
    scope: str,
    use_when: str,
    owns: str,
    publishes: str,
    consumes: str,
    owner: str,
) -> None:
    index = repo / "docs/agents/README.md"
    index_text = index.read_text(encoding="utf-8")
    row = f"| `{name}` | [contexts/{name}.md](contexts/{name}.md) | {use_when} |"
    if "\n## Card rules" not in index_text:
        raise SystemExit("docs/agents/README.md is missing the Card rules section")
    index.write_text(
        index_text.replace("\n\n## Card rules", f"\n{row}\n\n## Card rules", 1),
        encoding="utf-8",
    )

    root = repo / "AGENTS.md"
    root_text = root.read_text(encoding="utf-8")
    if "\n## Read next" not in root_text:
        raise SystemExit("AGENTS.md is missing the Read next section")
    root_row = f"| {name} | [{name}](/docs/agents/contexts/{name}.md) |"
    root.write_text(
        root_text.replace("\n## Read next", f"\n{root_row}\n## Read next", 1),
        encoding="utf-8",
    )

    context_map = repo / "docs/domain/context-map.md"
    map_text = context_map.read_text(encoding="utf-8")
    if "\n## Future contexts" not in map_text:
        raise SystemExit("context-map.md is missing the Future contexts section")
    section = (
        f"\n### {name}\n\n"
        f"{scope}. Owns: {owns} Publishes: {publishes} Consumes: {consumes}.\n"
    )
    map_text = map_text.replace("\n## Future contexts", section + "\n## Future contexts", 1)
    map_text = map_text.replace(
        "It should not be created now.",
        "Contexts are added only through `make new-context` and review.",
    )
    context_map.write_text(map_text, encoding="utf-8")

    entry = {
        "path": f"docs/agents/contexts/{name}.md",
        "owner": owner,
        "mode": "review",
        "freshness": "on change",
        "triggers": [
            f"docs/agents/contexts/{name}.md",
            scope,
            "docs/domain/context-map.md",
            "docs/domain/glossary.yaml",
        ],
        "sources": [
            f"docs/agents/contexts/{name}.md",
            "docs/domain/context-map.md",
            "docs/domain/glossary.yaml",
        ],
        "notes": f"Agent context card for the {name} bounded context.",
    }
    insert_manifest_entry(repo, entry)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True, help="kebab-case bounded-context name")
    parser.add_argument("--scope", required=True, help="path/glob owned by the context")
    parser.add_argument("--owner", default="factory-owner")
    parser.add_argument("--owns", required=True, help="core responsibilities")
    parser.add_argument("--publishes", required=True, help="contracts/interfaces/artifacts")
    parser.add_argument("--consumes", required=True, help="external contracts/artifacts")
    parser.add_argument("--use-when", default=None, help="index use-when text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if not NAME_RE.fullmatch(args.name):
        raise SystemExit("name must be kebab-case, e.g. checkout")
    if (Path("docs/agents/contexts") / f"{args.name}.md").exists():
        raise SystemExit(f"card already exists: docs/agents/contexts/{args.name}.md")
    root_lines = len(Path("AGENTS.md").read_text(encoding="utf-8").splitlines())
    if root_lines + 1 > 100:
        raise SystemExit("root budget pressure; use skills/agents-md-budget, then rerun")

    use_when = args.use_when or f"Changes in `{args.scope}`"
    if args.dry_run:
        print(render_card(args.name, args.scope, args.owner, args.owns, args.publishes, args.consumes))
        return 0

    card = Path("docs/agents/contexts") / f"{args.name}.md"
    card.write_text(
        render_card(args.name, args.scope, args.owner, args.owns, args.publishes, args.consumes),
        encoding="utf-8",
    )
    update_indexes(
        Path("."),
        args.name,
        args.scope,
        use_when,
        args.owns,
        args.publishes,
        args.consumes,
        args.owner,
    )
    result = subprocess.run(
        [sys.executable, "scripts/check_agents_md.py", "--repo", "."],
        text=True,
        capture_output=True,
    )
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, file=sys.stderr, end="")
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
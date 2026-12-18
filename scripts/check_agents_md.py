#!/usr/bin/env python3
"""Check the AGENTS.md hierarchy and rule format.

This is a deterministic format/consistency check. It does not judge semantic
compliance of agent behavior; use review/evals for that.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import TypedDict

RULE_RE = re.compile(
    r"^###\s+([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-\d{3})\s+—\s+(.+?)\s*$"
)
FIELD_RE = {
    "Trigger": re.compile(r"^\s*-\s+\*\*Trigger:\*\*\s*(.*?)\s*$"),
    "Action": re.compile(r"^\s*-\s+\*\*Action:\*\*\s*(.*?)\s*$"),
    "Expected outcome": re.compile(r"^\s*-\s+\*\*Expected outcome:\*\*\s*(.*?)\s*$"),
    "Verification": re.compile(r"^\s*-\s+\*\*Verification:\*\*\s*(.*?)\s*$"),
    "Enforcement": re.compile(r"^\s*-\s+\*\*Enforcement:\*\*\s*(.*?)\s*$"),
}
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
PLACEHOLDER_RE = re.compile(r"\b(TBD|TODO)\b|<(?!branch>)[^>\n]+>")
MAX_LINES = {"/AGENTS.md": 150}


class Rule(TypedDict):
    id: str
    title: str
    lines: list[str]


def parse_frontmatter(text: str) -> dict[str, str] | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None
    meta: dict[str, str] = {}
    for line in lines[1:end]:
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip().strip('"').strip("'")
    return meta


def parse_rules(text: str) -> list[Rule]:
    rules: list[Rule] = []
    current: Rule | None = None
    for line in text.splitlines():
        match = RULE_RE.match(line)
        if match:
            current = {"id": match.group(1), "title": match.group(2), "lines": []}
            rules.append(current)
            continue
        if current is not None and (line.startswith("## ") or line.startswith("# ")):
            current = None
            continue
        if current is not None:
            current["lines"].append(line)
    return rules


def field(lines: list[str], name: str) -> str | None:
    pattern = FIELD_RE[name]
    for line in lines:
        match = pattern.match(line)
        if match:
            return match.group(1).strip()
    return None


def check_links(path: Path, text: str, repo: Path, issues: list[str]) -> None:
    for match in LINK_RE.finditer(text):
        target = match.group(1).strip()
        if target.startswith(("http://", "https://", "mailto:")):
            continue
        target = target.split("#", 1)[0]
        if not target:
            continue
        if target.startswith("/"):
            candidate = (repo / target.lstrip("/")).resolve()
        else:
            candidate = (path.parent / target).resolve()
        if not candidate.exists():
            issues.append(f"{path}: broken link '{match.group(1)}' -> {candidate}")


def check_file(
    path: Path,
    repo: Path,
    all_ids: set[str],
    issues: list[str],
    warnings: list[str],
) -> int:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        issues.append(f"{path}: cannot read: {exc}")
        return 0

    meta = parse_frontmatter(text)
    if meta is None:
        issues.append(f"{path}: missing YAML frontmatter (id/scope/owner/status)")
    else:
        for key in ("id", "scope", "owner", "status"):
            if not meta.get(key):
                issues.append(f"{path}: frontmatter missing '{key}'")

    if PLACEHOLDER_RE.search(text):
        issues.append(f"{path}: contains TBD/TODO or placeholder text")

    rules = parse_rules(text)
    if not rules:
        issues.append(f"{path}: no normative rule headings found")

    rule_limit = MAX_LINES.get(f"/{path.relative_to(repo).as_posix()}", 100)
    if len(text.splitlines()) > rule_limit:
        issues.append(
            f"{path}: {len(text.splitlines())} lines exceeds limit {rule_limit}"
        )

    for rule in rules:
        rule_id = str(rule["id"])
        if rule_id in all_ids:
            issues.append(f"{path}: duplicate rule ID '{rule_id}'")
        all_ids.add(rule_id)

        lines = rule["lines"]  # type: ignore[assignment]
        action = field(lines, "Action")
        verification = field(lines, "Verification")
        enforcement = field(lines, "Enforcement")
        trigger = field(lines, "Trigger")
        expected = field(lines, "Expected outcome")

        if not action:
            issues.append(f"{path}: rule {rule_id} missing Action")
        if not verification:
            issues.append(f"{path}: rule {rule_id} missing Verification")
        if not enforcement:
            issues.append(f"{path}: rule {rule_id} missing Enforcement")
        if trigger and not expected:
            issues.append(f"{path}: rule {rule_id} has Trigger but no Expected outcome")
        if action and not re.search(r"\b(MUST|SHOULD|MAY)\b", action):
            issues.append(
                f"{path}: rule {rule_id} Action lacks an RFC 2119 keyword "
                "(MUST/SHOULD/MAY)"
            )

    check_links(path, text, repo, issues)
    return len(rules)


def parse_map(path: Path, repo: Path, issues: list[str]) -> list[tuple[Path, str]]:
    if not path.exists():
        issues.append(f"{path}: AGENTS.md map is missing")
        return []
    entries: list[tuple[Path, str]] = []
    seen: set[Path] = set()
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) != 5:
            continue
        if cells[0].lower() == "path" or all(set(cell) <= {"-", ":"} for cell in cells):
            continue
        path_cell, _scope, _why, _owner, status = cells
        if not path_cell.startswith("/"):
            issues.append(f"{path}: map path must start with '/': {path_cell}")
            continue
        candidate = (repo / path_cell.lstrip("/")).resolve()
        if candidate in seen:
            issues.append(f"{path}: duplicate map entry '{path_cell}'")
        seen.add(candidate)
        if not candidate.exists() or not candidate.is_file():
            issues.append(f"{path}: mapped file does not exist: {path_cell}")
        elif candidate.name != "AGENTS.md":
            issues.append(f"{path}: mapped file is not AGENTS.md: {path_cell}")
        if status not in {"active", "deprecated"}:
            issues.append(f"{path}: map status must be active/deprecated: {status}")
        entries.append((candidate, path_cell))
    return entries


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="repository root (default: .)")
    args = parser.parse_args()
    repo = Path(args.repo).resolve()

    issues: list[str] = []
    warnings: list[str] = []
    all_ids: set[str] = set()

    map_entries = parse_map(repo / "docs/factory/agents-map.md", repo, issues)
    mapped_paths = {path for path, _ in map_entries}

    agents = sorted(
        path
        for path in repo.rglob("AGENTS.md")
        if ".git" not in path.parts
    )
    if not agents:
        issues.append("No AGENTS.md files found")

    for path in agents:
        if path not in mapped_paths:
            issues.append(f"{path}: AGENTS.md is not listed in docs/factory/agents-map.md")

    if (repo / "AGENTS.md") not in mapped_paths:
        issues.append("Root /AGENTS.md is not mapped")

    for path in agents:
        check_file(path, repo, all_ids, issues, warnings)

    if issues:
        print("AGENTS.md check failed")
        for issue in issues:
            print(f"ERROR: {issue}")
        for warning in warnings:
            print(f"WARNING: {warning}")
        return 1

    print(
        f"OK: {len(agents)} AGENTS.md file(s), {len(all_ids)} rule(s), "
        f"{len(map_entries)} map entr(y/ies)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
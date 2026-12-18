#!/usr/bin/env python3
"""Validate and generate the domain/ubiquitous-language register.

The glossary is canonical. The markdown file is generated and must not be edited
directly. Validation also checks that the generated file is current.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

import yaml


ALLOWED_STATUSES = {"canonical", "proposed", "deprecated"}
ALLOWED_CONTEXTS = {"factory-operations"}
REQUIRED_TERM_FIELDS = ("id", "term", "definition", "context", "status", "owner")


def _repo_path(repo: str | Path, relative: str) -> Path:
    return Path(repo).resolve() / relative


def _load_glossary(repo: str | Path) -> dict[str, Any]:
    path = _repo_path(repo, "docs/domain/glossary.yaml")
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"missing glossary: {path}") from exc
    except yaml.YAMLError as exc:
        raise ValueError(f"invalid glossary YAML: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("glossary must be a mapping")
    if not isinstance(data.get("contexts"), list):
        raise ValueError("glossary.contexts must be a list")
    if not isinstance(data.get("terms"), list):
        raise ValueError("glossary.terms must be a list")
    return data


def _context_map(data: dict[str, Any]) -> dict[str, dict[str, Any]]:
    contexts: dict[str, dict[str, Any]] = {}
    for item in data["contexts"]:
        if not isinstance(item, dict):
            raise ValueError("each context must be a mapping")
        context_id = str(item.get("id") or "").strip()
        if not context_id:
            raise ValueError("context id is required")
        if context_id in contexts:
            raise ValueError(f"duplicate context id: {context_id}")
        contexts[context_id] = item
    return contexts


def _term_map(terms: list[Any]) -> dict[str, dict[str, Any]]:
    terms_by_id: dict[str, dict[str, Any]] = {}
    terms_by_name: dict[str, dict[str, Any]] = {}
    for item in terms:
        if not isinstance(item, dict):
            raise ValueError("each term must be a mapping")
        term_id = str(item.get("id") or "").strip()
        term_name = str(item.get("term") or "").strip()
        if not term_id:
            raise ValueError("term id is required")
        if not term_name:
            raise ValueError(f"term name is required for {term_id}")
        if term_id in terms_by_id:
            raise ValueError(f"duplicate term id: {term_id}")
        if term_name.lower() in terms_by_name:
            raise ValueError(f"duplicate term name: {term_name}")
        terms_by_id[term_id] = item
        terms_by_name[term_name.lower()] = item
    return terms_by_id


def _check_references(
    item: dict[str, Any],
    terms_by_id: dict[str, dict[str, Any]],
    terms_by_name: dict[str, dict[str, Any]],
    errors: list[str],
) -> None:
    related = item.get("related", [])
    if related is None:
        related = []
    if not isinstance(related, list):
        errors.append(f"{item.get('id', 'term')}: related must be a list")
        return
    for ref in related:
        text = str(ref)
        if text not in terms_by_id and text.lower() not in terms_by_name:
            errors.append(f"{item.get('id', 'term')}: unknown related reference: {text}")


def validate(repo: str | Path) -> tuple[list[str], str]:
    """Return validation errors and the generated markdown."""
    data = _load_glossary(repo)
    try:
        contexts = _context_map(data)
        terms = data["terms"]
        terms_by_id = _term_map(terms)
    except ValueError as exc:
        return [str(exc)], ""
    terms_by_name = {name.lower(): item for name, item in zip(
        [str(item.get("term", "")) for item in terms],
        terms,
    )}
    errors: list[str] = []

    for context_id, context in contexts.items():
        for field in ("name", "status", "owner"):
            if not str(context.get(field) or "").strip():
                errors.append(f"context {context_id}: missing {field}")
        if str(context.get("status") or "") not in ALLOWED_STATUSES:
            errors.append(f"context {context_id}: invalid status")
        if context_id not in ALLOWED_CONTEXTS:
            errors.append(
                f"context {context_id}: not an allowed context "
                f"(allowed: {sorted(ALLOWED_CONTEXTS)})"
            )

    for item in terms:
        if not isinstance(item, dict):
            errors.append("each term must be a mapping")
            continue
        term_id = str(item.get("id") or "")
        label = term_id or "<missing id>"
        for field in REQUIRED_TERM_FIELDS:
            if field not in item or not str(item.get(field) or "").strip():
                errors.append(f"{label}: missing {field}")
        status = str(item.get("status") or "")
        if status and status not in ALLOWED_STATUSES:
            errors.append(f"{label}: invalid status {status}")
        context = str(item.get("context") or "")
        if context and context not in contexts:
            errors.append(f"{label}: unknown context {context}")
        for field in ("aliases", "related", "artifacts"):
            if field in item and item[field] is not None and not isinstance(item[field], list):
                errors.append(f"{label}: {field} must be a list")
        if "avoid" in item and item["avoid"] is not None and not isinstance(item["avoid"], (str, list)):
            errors.append(f"{label}: avoid must be a string or list")
        _check_references(item, terms_by_id, terms_by_name, errors)

    generated = generate_markdown(data)
    generated_path = _repo_path(repo, "docs/domain/ubiquitous-language.md")
    try:
        current = generated_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        errors.append(f"missing generated file: {generated_path.relative_to(Path(repo).resolve())}")
        current = ""
    if current and current != generated:
        errors.append("generated file is stale; run: python3 scripts/domain_docs.py generate --repo .")
    return errors, generated


def _format_list(values: Any) -> str:
    if not values:
        return ""
    return ", ".join(str(value) for value in values)


def generate_markdown(data: dict[str, Any]) -> str:
    contexts = _context_map(data)
    terms_by_id = _term_map(data["terms"])
    terms_by_name = {name.lower(): item for name, item in zip(
        [str(item.get("term", "")) for item in data["terms"]],
        data["terms"],
    )}
    lines = [
        "# Ubiquitous Language",
        "",
        "Generated from `docs/domain/glossary.yaml`. Do not edit this file directly.",
        "",
    ]

    for context_id in sorted(contexts):
        context = contexts[context_id]
        lines.extend(
            [
                f"## {context_id} — {context.get('name', context_id)}",
                "",
                str(context.get("description", "")).strip(),
                "",
            ]
        )
        context_terms = [
            item for item in data["terms"]
            if isinstance(item, dict) and str(item.get("context") or "") == context_id
        ]
        context_terms.sort(key=lambda item: str(item.get("term", "")))
        for item in context_terms:
            term_id = str(item.get("id", ""))
            lines.extend([f"### {item.get('term', term_id)}", ""])
            lines.append(f"**Definition:** {item.get('definition', '')}")
            lines.append(f"**Status:** {item.get('status', '')}")
            lines.append(f"**Owner:** {item.get('owner', '')}")
            if item.get("aliases"):
                lines.append(f"**Aliases:** {_format_list(item['aliases'])}")
            if item.get("avoid"):
                avoid = item["avoid"]
                avoid_text = _format_list(avoid) if isinstance(avoid, list) else str(avoid)
                lines.append(f"**Avoid:** {avoid_text}")
            if item.get("related"):
                related = []
                for ref in item["related"]:
                    ref_text = str(ref)
                    target = terms_by_id.get(ref_text) or terms_by_name.get(ref_text.lower())
                    related.append(str(target.get("term", ref_text)) if target else ref_text)
                lines.append(f"**Related:** {_format_list(related)}")
            examples = item.get("examples")
            if isinstance(examples, dict):
                if examples.get("good"):
                    lines.append(f"**Example:** {examples['good']}")
                if examples.get("bad"):
                    lines.append(f"**Anti-example:** {examples['bad']}")
            if item.get("artifacts"):
                lines.append(f"**Artifacts:** {_format_list(item['artifacts'])}")
            lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def generate(repo: str | Path) -> int:
    data = _load_glossary(repo)
    output = generate_markdown(data)
    path = _repo_path(repo, "docs/domain/ubiquitous-language.md")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(output, encoding="utf-8")
    print(f"generated {path.relative_to(Path(repo).resolve())}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate or generate the domain register.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    for name in ("validate", "generate"):
        subparser = subparsers.add_parser(name)
        subparser.add_argument("--repo", default=".")
    args = parser.parse_args(argv)

    try:
        if args.command == "generate":
            return generate(args.repo)
        errors, _ = validate(args.repo)
        if errors:
            for error in errors:
                print(f"domain lint: {error}", file=sys.stderr)
            return 1
        print("OK: domain register and generated file are consistent")
        return 0
    except (ValueError, OSError) as exc:
        print(f"domain lint: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
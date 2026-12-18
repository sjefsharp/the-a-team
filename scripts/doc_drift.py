#!/usr/bin/env python3
"""Read-only documentation drift detector.

Scans git changes (worktree, staged, last commit, or a branch) and matches them
against a manifest of documentation sources/triggers. It never edits files.

Exit codes:
  0  report produced (default report-only)
  1  --fail-on high and at least one high-confidence candidate
  2  bad input / git / manifest error
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def run_git(repo: Path, args: list[str]) -> str:
    proc = subprocess.run(
        ["git", *args],
        cwd=str(repo),
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"git {' '.join(args)} failed")
    return proc.stdout


def _safe_ref(value: str) -> str:
    if value.startswith("-"):
        raise ValueError("git ref must not start with '-'")
    if not re.fullmatch(r"[A-Za-z0-9_./-]+", value):
        raise ValueError("git ref contains unsupported characters")
    return value


def _inside_repo(repo: Path, value: str, label: str) -> Path:
    candidate = Path(value).expanduser()
    if not candidate.is_absolute():
        candidate = repo / candidate
    resolved = candidate.resolve()
    try:
        resolved.relative_to(repo)
    except ValueError as exc:
        raise ValueError(f"{label} must be inside {repo}") from exc
    return resolved


def parse_paths(output: str) -> list[str]:
    paths: set[str] = set()
    for line in output.splitlines():
        value = line.strip()
        if not value:
            continue
        paths.add(value.lstrip("./"))
    return sorted(paths)


def changed_files(repo: Path, scope: str, base: str | None, include_untracked: bool) -> list[str]:
    if scope == "staged":
        output = run_git(repo, ["diff", "--cached", "--name-only"])
    elif scope == "last-commit":
        output = run_git(repo, ["diff-tree", "--root", "--no-commit-id", "--name-only", "-r", "HEAD"])
    elif scope == "branch":
        if not base:
            raise RuntimeError("branch scope requires --base")
        merge_base = run_git(repo, ["merge-base", "HEAD", base]).strip().splitlines()
        if not merge_base or not merge_base[0]:
            raise RuntimeError(f"no merge base between HEAD and {base}")
        output = run_git(repo, ["diff", "--name-only", f"{merge_base[0]}...HEAD"])
    else:
        # Worktree: tracked changes against HEAD (staged and unstaged), plus
        # untracked files. This is the common "what changed on disk" case.
        try:
            output = run_git(repo, ["diff", "--name-only", "HEAD"])
        except RuntimeError:
            # Unborn branch: use staged changes as the tracked set.
            output = run_git(repo, ["diff", "--cached", "--name-only"])
        if include_untracked:
            output += "\n" + run_git(repo, ["ls-files", "--others", "--exclude-standard"])

    return parse_paths(output)


def glob_to_regex(pattern: str) -> re.Pattern[str]:
    pattern = pattern.replace("\\", "/")
    if pattern.startswith("./"):
        pattern = pattern[2:]
    out: list[str] = ["^"]
    i = 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif pattern[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pattern[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    out.append("$")
    return re.compile("".join(out))


def load_manifest(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise RuntimeError(f"manifest not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"manifest is not valid JSON: {path}: {exc}") from exc

    docs = data.get("docs")
    if not isinstance(docs, list):
        raise RuntimeError("manifest must contain a 'docs' array")
    for index, entry in enumerate(docs):
        if not isinstance(entry, dict):
            raise RuntimeError(f"manifest docs[{index}] is not an object")
        for key in ("path", "owner", "mode", "triggers", "sources"):
            if key not in entry:
                raise RuntimeError(f"manifest docs[{index}] missing '{key}'")
        if not isinstance(entry["triggers"], list) or not isinstance(entry["sources"], list):
            raise RuntimeError(f"manifest docs[{index}] triggers/sources must be arrays")
        if entry["mode"] not in {"propose", "review", "auto"}:
            raise RuntimeError(f"manifest docs[{index}] has unsupported mode: {entry['mode']}")
    return data


def match_doc(
    entry: dict[str, Any],
    changed: str,
    compiled: dict[tuple[str, str], re.Pattern[str]],
) -> list[str]:
    reasons: list[str] = []
    for kind in ("triggers", "sources"):
        patterns = entry.get(kind, [])
        label = "trigger" if kind == "triggers" else "source"
        for pattern in patterns:
            key = (kind, pattern)
            if key not in compiled:
                compiled[key] = glob_to_regex(pattern)
            if compiled[key].match(changed):
                reasons.append(f"{label}:{pattern}")
    return reasons


def confidence(entry: dict[str, Any], changed: str, reasons: list[str]) -> str:
    if changed == entry["path"]:
        return "high"
    matched = [reason.split(":", 1)[1] for reason in reasons]
    if any(pattern == changed for pattern in matched):
        return "high"
    broad = any(pattern in {"*", "**", "**/*"} or pattern.endswith("/**/*") for pattern in matched)
    if broad:
        return "low"
    if any("*" in pattern for pattern in matched):
        return "medium"
    return "high"


def build_report(repo: Path, manifest_path: Path, scope: str, base: str | None, include_untracked: bool) -> dict[str, Any]:
    try:
        run_git(repo, ["rev-parse", "--is-inside-work-tree"])
    except RuntimeError as exc:
        raise RuntimeError(f"{repo} is not a git working tree") from exc
    manifest = load_manifest(manifest_path)
    changed = changed_files(repo, scope, base, include_untracked)
    compiled: dict[tuple[str, str], re.Pattern[str]] = {}
    candidates: list[dict[str, Any]] = []

    for entry in manifest["docs"]:
        for path in changed:
            reasons = match_doc(entry, path, compiled)
            if not reasons:
                continue
            candidates.append(
                {
                    "path": entry["path"],
                    "owner": entry["owner"],
                    "mode": entry["mode"],
                    "freshness": entry.get("freshness", "on change"),
                    "confidence": confidence(entry, path, reasons),
                    "reasons": reasons,
                    "suggested_action": "review before editing" if entry["mode"] == "review" else "propose update",
                    "notes": entry.get("notes", ""),
                }
            )

    # Deduplicate by document and merge all matching reasons.
    unique: dict[str, dict[str, Any]] = {}
    for item in candidates:
        if item["path"] not in unique:
            unique[item["path"]] = item
        else:
            existing = unique[item["path"]]
            existing["reasons"] = sorted(set(existing["reasons"] + item["reasons"]))
            existing["confidence"] = (
                "high"
                if "high" in {existing["confidence"], item["confidence"]}
                else "medium"
                if "medium" in {existing["confidence"], item["confidence"]}
                else "low"
            )
    candidates = sorted(
        unique.values(),
        key=lambda item: (
            {"high": 0, "medium": 1, "low": 2}[item["confidence"]],
            item["path"],
        ),
    )

    try:
        head = run_git(repo, ["rev-parse", "HEAD"]).strip()
    except RuntimeError:
        head = ""

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "repo": str(repo),
        "scope": scope,
        "base": base,
        "include_untracked": include_untracked,
        "head": head,
        "changed_count": len(changed),
        "candidate_count": len(candidates),
        "policy": manifest.get("policy", {}),
        "changed_files": changed,
        "candidates": candidates,
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Documentation drift report",
        "",
        f"- Scope: `{report['scope']}`",
        f"- Repo: `{report['repo']}`",
        f"- HEAD: `{report['head'] or 'unborn'}`",
        f"- Changed files: {report['changed_count']}",
        f"- Candidate documents: {report['candidate_count']}",
        f"- Auto-merge: `{str(report.get('policy', {}).get('auto_merge', False)).lower()}`",
        "",
    ]
    if report["changed_files"]:
        lines.extend(["## Changed files", ""])
        lines.extend(f"- `{path}`" for path in report["changed_files"])
        lines.append("")
    else:
        lines.extend(["No changed files were detected.", ""])

    lines.extend(["## Candidate documents", ""])
    if not report["candidates"]:
        lines.append("No documentation candidates matched the changed paths.")
        return "\n".join(lines) + "\n"

    lines.extend(
        [
            "| Document | Owner | Mode | Confidence | Reasons | Suggested action |",
            "|---|---|---|---|---|---|",
        ]
    )
    for item in report["candidates"]:
        reasons = "<br>".join(f"`{reason}`" for reason in item["reasons"])
        lines.append(
            f"| `{item['path']}` | {item['owner']} | {item['mode']} | {item['confidence']} | {reasons} | {item['suggested_action']} |"
        )
    lines.append("")
    lines.append(
        "Phase 1 is read-only: proposals need owner/agent review. "
        "Session-data curation is a separate privacy-gated lane."
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only documentation drift detector")
    parser.add_argument("--repo", default=".", help="repository root (default: .)")
    parser.add_argument("--manifest", default="docs/factory/docs-manifest.json", help="manifest path (default: docs/factory/docs-manifest.json)")
    parser.add_argument(
        "--scope",
        choices=("worktree", "staged", "last-commit", "branch"),
        default="worktree",
        help="what to scan (default: worktree)",
    )
    parser.add_argument("--base", default=None, help="base ref for --scope branch (default: origin/main)")
    parser.add_argument("--format", choices=("json", "md"), default="md", help="stdout format")
    parser.add_argument("--report", default=None, help="write the report to this path as well")
    parser.add_argument("--no-untracked", action="store_true", help="exclude untracked files in worktree scope")
    parser.add_argument(
        "--fail-on",
        choices=("none", "high"),
        default="none",
        help="exit 1 on high-confidence candidates (default: report only)",
    )
    args = parser.parse_args()

    try:
        repo = Path(args.repo).resolve()
        manifest_path = _inside_repo(repo, args.manifest, "--manifest")
        base = args.base or ("origin/main" if args.scope == "branch" else None)
        if base:
            base = _safe_ref(base)
        report = build_report(
            repo,
            manifest_path,
            args.scope,
            base,
            not args.no_untracked,
        )
    except (RuntimeError, ValueError) as exc:
        print(f"doc_drift: {exc}", file=sys.stderr)
        return 2

    output = render_markdown(report) if args.format == "md" else json.dumps(report, indent=2, sort_keys=True) + "\n"
    try:
        if args.report:
            report_path = _inside_repo(repo, args.report, "--report")
            report_path.parent.mkdir(parents=True, exist_ok=True)
            report_path.write_text(output, encoding="utf-8")
            print(f"wrote {report_path}", file=sys.stderr)
        else:
            print(output, end="")
    except ValueError as exc:
        print(f"doc_drift: {exc}", file=sys.stderr)
        return 2

    if args.fail_on == "high" and any(item["confidence"] == "high" for item in report["candidates"]):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
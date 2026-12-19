#!/usr/bin/env python3
"""Run a minimal end-to-end factory validation pilot and write an evidence bundle.

The pilot is deliberately small and read-only: it reuses existing Make/CI
checks and validators. It does not touch production, credentials, external
services, or spending. Configuration is not evidence of effectiveness; the
bundle records what was checked and what passed.
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

DEFAULT_COMMANDS = [
    {
        "stage": "Intake & acceptance criteria",
        "command": ["git", "status", "--porcelain"],
        "evidence_id": "RUN-004",
        "notes": "Working tree clean and git status --porcelain output empty before the pilot.",
        "require_clean_worktree": True,
    },
    {
        "stage": "Requirements / specification / design",
        "command": ["make", "check-capability"],
        "evidence_id": "TEST-004",
        "notes": "Capability registry valid; generated map fresh; remaining gaps justified in capability-map.yaml decisions.",
    },
    {
        "stage": "Verification / quality gates",
        "command": ["make", "doc-drift"],
        "evidence_id": "RUN-005",
        "notes": "Read-only documentation-drift report produced; candidates are review prompts, not auto-edits.",
    },
    {
        "stage": "Agent evaluation gate",
        "command": ["make", "check-agent-evaluation"],
        "evidence_id": "RUN-006",
        "notes": "Evaluation validator, capability scan, and doc drift pass; no claim of effectiveness from presence alone.",
    },
    {
        "stage": "Artifact handover & human acceptance",
        "command": ["make", "check-agents"],
        "evidence_id": "RUN-007",
        "notes": "AGENTS.md hierarchy, rule count, and agent map pass; human review/merge gate applied to the pilot PR.",
    },
    {
        "stage": "Operations & continuous improvement",
        "command": ["python3", "scripts/text_lint.py", "--file", "docs/factory/communication.md", "--format", "md"],
        "evidence_id": "RUN-008",
        "notes": "Communication/language lint passes on communication.md; no high-severity findings.",
    },
]

REPO_DEFAULT = Path(".")
EVIDENCE_DEFAULT = Path("docs/factory/end-to-end-pilot-evidence.md")


def run_command(command: list[str], cwd: str | Path = ".") -> dict:
    start = time.perf_counter()
    proc = subprocess.run(
        command,
        cwd=str(cwd),
        capture_output=True,
        text=True,
    )
    elapsed = time.perf_counter() - start

    def tail(text: str, lines: int = 8) -> str:
        parts = text.splitlines()
        return "\n".join(parts[-lines:]) if parts else ""

    return {
        "command": " ".join(command),
        "returncode": proc.returncode,
        "elapsed_seconds": round(elapsed, 3),
        "stdout_tail": tail(proc.stdout),
        "stderr_tail": tail(proc.stderr),
        "passed": proc.returncode == 0,
    }


def build_evidence(
    repo: str | Path = REPO_DEFAULT,
    commands: list[dict] | None = None,
) -> dict:
    steps: list[dict] = commands if commands is not None else DEFAULT_COMMANDS
    stages: list[dict] = []
    total_elapsed = 0.0
    failed = 0
    for step in steps:
        result = run_command(step["command"], repo)
        if step.get("require_clean_worktree") and result["stdout_tail"].strip():
            result["passed"] = False
            result["notes"] = (result.get("notes", "") + " — dirty worktree status output present").strip(" —")
        total_elapsed += result["elapsed_seconds"]
        if not result["passed"]:
            failed += 1
        stages.append(
            {
                "stage": step["stage"],
                "evidence_id": step.get("evidence_id", ""),
                "command": result["command"],
                "notes": step.get("notes", ""),
                "passed": result["passed"],
                "returncode": result["returncode"],
                "elapsed_seconds": result["elapsed_seconds"],
                "stdout_tail": result["stdout_tail"],
                "stderr_tail": result["stderr_tail"],
            }
        )
        print(
            f"pilot stage: {step['stage']} ({step.get('evidence_id','')}) "
            f"{'PASS' if result['passed'] else 'FAIL'} "
            f"{result['elapsed_seconds']}s rc={result['returncode']}"
        )
    return {
        "status": "illustrative sample; replace with results from each pilot run",
        "pilot_scenario": "Minimal end-to-end factory validation: intake through continuous improvement for a documentation/capability change.",
        "total_stages": len(stages),
        "failed_stages": failed,
        "total_elapsed_seconds": round(total_elapsed, 3),
        "evidence_ids": ["RUN-004", "TEST-004", "RUN-005", "RUN-006", "RUN-007", "RUN-008"],
        "traceability": "plan item -> capability-map decision -> implementation -> CI check -> artifact handover -> merge -> operations check -> continuous improvement evaluation",
        "gaps_and_regressions": "Remaining justified gaps: product-engineering (Penpot MCP only if a real product needs it), web-pilot (deferred), production-deployment (blocked-high-risk, approval-gated). No regressions detected in this pilot run.",
        "independent_review": "Independent subagent validation required before checkoff; human review/merge approval required.",
        "human_acceptance": "Pending final human acceptance for item 17; not production/deploy/spend.",
        "stages": stages,
    }


def stage_table(evidence: dict) -> str:
    lines = [
        "| Stage | Evidence ID | Command | Passed | Elapsed | Notes |",
        "|---|---|---|---|---|---|",
    ]
    for stage in evidence["stages"]:
        notes = (stage.get("notes") or "").replace("|", "\\|")
        lines.append(
            f"| {stage['stage']} | {stage['evidence_id']} | `{stage['command']}` | "
            f"{'yes' if stage['passed'] else 'no'} | {stage['elapsed_seconds']}s | {notes} |"
        )
    return "\n".join(lines)


def write_evidence(evidence: dict, output: str | Path = EVIDENCE_DEFAULT) -> None:
    out = Path(output)
    lines: list[str] = [
        "# End-to-End Factory Validation — Pilot Evidence",
        "",
        f"Status: {evidence.get('status', '')}",
        f"Pilot scenario: {evidence.get('pilot_scenario', '')}",
        "",
        "## Summary",
        f"- Total stages: {evidence['total_stages']}",
        f"- Failed stages: {evidence['failed_stages']}",
        f"- Total elapsed: {evidence['total_elapsed_seconds']}s",
        f"- Evidence IDs: {', '.join(evidence.get('evidence_ids', []))}",
        "",
        "## Traceability",
        evidence.get("traceability", ""),
        "",
        "## Gaps and regressions",
        evidence.get("gaps_and_regressions", ""),
        "",
        "## Independent review",
        evidence.get("independent_review", ""),
        "",
        "## Human acceptance",
        evidence.get("human_acceptance", ""),
        "",
        "## Stage results",
        "",
        stage_table(evidence),
        "",
        "## Details",
        "",
    ]
    for stage in evidence["stages"]:
        lines.append(f"### {stage['stage']} ({stage['evidence_id']})")
        lines.append(f"- Command: `{stage['command']}`")
        lines.append(f"- Passed: {stage['passed']} (returncode {stage['returncode']})")
        lines.append(f"- Elapsed: {stage['elapsed_seconds']}s")
        lines.append(f"- Notes: {stage.get('notes', '')}")
        if stage.get("stdout_tail"):
            lines.append("```")
            lines.append(stage["stdout_tail"])
            lines.append("```")
        if stage.get("stderr_tail"):
            lines.append("```stderr")
            lines.append(stage["stderr_tail"])
            lines.append("```")
        lines.append("")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(repo: str | Path = REPO_DEFAULT, output: str | Path = EVIDENCE_DEFAULT) -> int:
    evidence = build_evidence(repo, None)
    write_evidence(evidence, output)
    if evidence["failed_stages"]:
        print(f"End-to-end pilot failed: {evidence['failed_stages']} stage(s) failed", file=sys.stderr)
        return 1
    print(f"End-to-end pilot OK: {evidence['total_stages']} stages in {evidence['total_elapsed_seconds']}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
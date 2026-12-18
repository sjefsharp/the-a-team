#!/usr/bin/env python3
"""Mechanism pilot for the ambient ambition hook: 10 prompts, active and shadow."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "hooks" / "ambition_hook.py"

CASES = [
    ("speed-100x", "Make this 100x faster.", "goal"),
    ("delete-half", "Delete half the codebase without breaking anything.", "goal"),
    ("property-tests", "Turn every bug we have fixed into a property test.", "goal"),
    ("invariants", "Find all implicit invariants; prove them or find counterexamples.", "goal"),
    ("pipeline", "Replace the 40-file CI pipeline with one faster job.", "goal"),
    ("onboarding", "Cut onboarding from days to minutes.", "goal"),
    ("support-volume", "Answer 100x more tickets without new hires.", "goal"),
    ("release", "Automate the release process end to end.", "goal"),
    ("cost", "Cut cloud spend 50% without degrading reliability.", "goal"),
    ("product", "Write a design for a product that does not exist yet.", "goal"),
]


def _run(
    prompt: str,
    turn_id: str,
    shadow: bool,
    state: Path,
    shadow_log: Path,
) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["AMBITIOUS_HOOK_STATE"] = str(state)
    env["AMBITIOUS_HOOK_SHADOW_LOG"] = str(shadow_log)
    if shadow:
        env["AMBITIOUS_HOOK_SHADOW"] = "1"
    else:
        env.pop("AMBITIOUS_HOOK_SHADOW", None)
    cmd = [sys.executable, str(HOOK)]
    if shadow:
        cmd.append("--shadow")
    payload = json.dumps({"extra": {"turn_id": turn_id, "user_message": prompt}})
    return subprocess.run(
        cmd,
        input=payload,
        text=True,
        capture_output=True,
        env=env,
        check=False,
    )


def main() -> int:
    failures: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        active_state = tmp_path / "active.json"
        shadow_log = tmp_path / "shadow.jsonl"
        active_ok = 0
        for case_id, prompt, _kind in CASES:
            result = _run(prompt, f"active-{case_id}", False, active_state, shadow_log)
            if result.returncode != 0 or "AMBIENT AMBITION" not in result.stdout:
                failures.append(f"active:{case_id}")
            else:
                active_ok += 1
        shadow_ok = 0
        for case_id, prompt, _kind in CASES:
            result = _run(prompt, f"shadow-{case_id}", True, active_state, shadow_log)
            if result.returncode != 0 or result.stdout.strip() != "":
                failures.append(f"shadow:{case_id}")
        log_lines = (
            shadow_log.read_text(encoding="utf-8").splitlines()
            if shadow_log.exists()
            else []
        )
        logged_turns = set()
        for line in log_lines:
            try:
                logged_turns.add(json.loads(line)["turn_id"])
            except (json.JSONDecodeError, KeyError):
                pass
        expected_turns = {f"shadow-{case_id}" for case_id, _prompt, _kind in CASES}
        missing = expected_turns - logged_turns
        failures.extend(f"shadow-missing:{turn_id}" for turn_id in sorted(missing))
        shadow_ok = len(expected_turns & logged_turns)
    report = {
        "cases": len(CASES),
        "active_injections": active_ok,
        "shadow_logs": len(log_lines),
        "shadow_verified": shadow_ok,
        "failures": failures,
        "scope": "mechanism only; no real task quality metrics",
    }
    print(json.dumps(report, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
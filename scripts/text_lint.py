#!/usr/bin/env python3
"""Deterministic language lint for human-facing text.

This is a triage tool, not an AI detector or a quality guarantee. It checks
style patterns, placeholders, and URL syntax. It does not verify facts or
provenance.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Iterable


AI_ISMS = {
    "delve": "high",
    "tapestry": "high",
    "testament": "high",
    "delve into": "high",
    "tapestry of": "high",
    "testament to": "high",
    "navigate the landscape": "high",
    "it is important to note": "high",
    "it's worth noting": "warning",
    "in the landscape of": "warning",
    "vibrant": "warning",
    "pivotal": "warning",
    "crucial": "warning",
    "nuanced": "warning",
    "underscore": "warning",
    "multifaceted": "warning",
    "seamless": "warning",
    "robust": "warning",
    "leverage": "warning",
    "utilize": "warning",
    "moreover": "warning",
    "furthermore": "warning",
    "in conclusion": "warning",
}

FILLER = {
    "in order to": "warning",
    "due to the fact that": "warning",
    "at this point in time": "warning",
    "has the ability to": "warning",
    "each and every": "warning",
    "basic fundamentals": "warning",
}

HEDGES = {
    "could potentially": "warning",
    "might have some": "warning",
    "may possibly": "warning",
    "it is possible that": "warning",
}

COLLAB_ARTIFACTS = {
    "i hope this helps": "warning",
    "let me know if you have any questions": "warning",
    "please let me know": "warning",
    "great question": "warning",
    "you're absolutely right": "warning",
    "you are absolutely right": "warning",
    "excellent question": "warning",
    "good catch": "warning",
}

REASSURANCE = {
    "and that's okay": "warning",
    "you're not alone": "warning",
    "you are not alone": "warning",
    "there's nothing wrong with that": "warning",
    "there is nothing wrong with that": "warning",
}

PLACEHOLDERS = {
    "lorem ipsum": "high",
    "[insert": "high",
    "todo": "warning",
    "tbd": "warning",
    "fixme": "warning",
    "xxx": "warning",
}

PLACEHOLDER_URLS = {
    "https://example.com": "warning",
    "http://example.com": "warning",
    "https://example.org": "warning",
    "http://example.org": "warning",
    "href=\"#\"": "warning",
    "url: \"\"": "warning",
    "url=\"\"": "warning",
}

EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]"
)
PASSIVE_RE = re.compile(
    r"\b(?:is|are|was|were|be|been|being)\s+[a-z]+(?:ed|en)\b",
    re.IGNORECASE,
)
QUESTION_RE = re.compile(r"\?")
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")
WORD_RE = re.compile(r"\b[\w'-]+\b")


@dataclass
class Finding:
    rule: str
    severity: str
    line: int | None
    message: str
    snippet: str = ""


def _snippet(line: str) -> str:
    text = line.strip()
    return text[:240] + ("..." if len(text) > 240 else "")


def _prose_lines(text: str) -> list[tuple[int, str]]:
    """Return (line_number, text) for non-code prose lines."""
    result: list[tuple[int, str]] = []
    in_code = False
    for number, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if not in_code:
            result.append((number, line))
    return result


def _sentences(text: str) -> list[str]:
    return [part.strip() for part in SENTENCE_SPLIT_RE.split(text) if part.strip()]


def _words(sentence: str) -> int:
    return len(WORD_RE.findall(sentence))


def _find_phrase(
    line: str,
    phrases: dict[str, str],
    rule: str,
) -> list[Finding]:
    lower = line.lower()
    findings: list[Finding] = []
    for phrase, severity in phrases.items():
        if phrase in lower:
            findings.append(
                Finding(
                    rule=rule,
                    severity=severity,
                    line=None,
                    message=f"Matched phrase: “{phrase}”.",
                    snippet=_snippet(line),
                )
            )
    return findings


def lint_text(text: str, max_sentence: int = 35, max_paragraph: int = 6, max_em_dashes: int = 3) -> list[Finding]:
    findings: list[Finding] = []
    lines = _prose_lines(text)

    for line_number, line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        for phrase, severity in AI_ISMS.items():
            if phrase in stripped.lower():
                findings.append(
                    Finding(
                        rule="ai_ism",
                        severity=severity,
                        line=line_number,
                        message=f"Matched AI-ism: “{phrase}”.",
                        snippet=_snippet(stripped),
                    )
                )

        for phrase, severity in FILLER.items():
            if phrase in stripped.lower():
                findings.append(
                    Finding(
                        rule="filler",
                        severity=severity,
                        line=line_number,
                        message=f"Matched filler phrase: “{phrase}”.",
                        snippet=_snippet(stripped),
                    )
                )

        for phrase, severity in HEDGES.items():
            if phrase in stripped.lower():
                findings.append(
                    Finding(
                        rule="hedge",
                        severity=severity,
                        line=line_number,
                        message=f"Matched hedge phrase: “{phrase}”.",
                        snippet=_snippet(stripped),
                    )
                )

        for phrase, severity in COLLAB_ARTIFACTS.items():
            if phrase in stripped.lower():
                findings.append(
                    Finding(
                        rule="collaboration_artifact",
                        severity=severity,
                        line=line_number,
                        message=f"Matched collaborative artifact: “{phrase}”.",
                        snippet=_snippet(stripped),
                    )
                )

        for phrase, severity in REASSURANCE.items():
            if phrase in stripped.lower():
                findings.append(
                    Finding(
                        rule="reassurance",
                        severity=severity,
                        line=line_number,
                        message=f"Matched reassurance: “{phrase}”.",
                        snippet=_snippet(stripped),
                    )
                )

        for phrase, severity in PLACEHOLDERS.items():
            if phrase in stripped.lower():
                findings.append(
                    Finding(
                        rule="placeholder",
                        severity=severity,
                        line=line_number,
                        message=f"Matched placeholder: “{phrase}”.",
                        snippet=_snippet(stripped),
                    )
                )

        for url, severity in PLACEHOLDER_URLS.items():
            if url in stripped.lower():
                findings.append(
                    Finding(
                        rule="placeholder_url",
                        severity=severity,
                        line=line_number,
                        message=f"Matched placeholder URL: “{url}”.",
                        snippet=_snippet(stripped),
                    )
                )

        if PASSIVE_RE.search(stripped):
            findings.append(
                Finding(
                    rule="passive_voice",
                    severity="warning",
                    line=line_number,
                    message="Passive construction; use active voice when it is clearer.",
                    snippet=_snippet(stripped),
                )
            )

        if EMOJI_RE.search(stripped):
            findings.append(
                Finding(
                    rule="emoji",
                    severity="warning",
                    line=line_number,
                    message="Emoji present; remove unless the format expects it.",
                    snippet=_snippet(stripped),
                )
            )

        if len(re.findall(r"(?:^|\s)(?:[-*])\s+\*\*[^*]+\*\*:", stripped)) >= 1:
            # A single item is not a problem; the caller checks counts below.
            pass

        if QUESTION_RE.search(stripped):
            findings.append(
                Finding(
                    rule="question_mark",
                    severity="warning",
                    line=line_number,
                    message="Question present; keep it to the main ask.",
                    snippet=_snippet(stripped),
                )
            )

        sentences = _sentences(stripped)
        for sentence in sentences:
            if _words(sentence) > max_sentence:
                severity = "high" if _words(sentence) > max_sentence * 1.5 else "warning"
                findings.append(
                    Finding(
                        rule="long_sentence",
                        severity=severity,
                        line=line_number,
                        message=f"Sentence has {_words(sentence)} words (limit {max_sentence}).",
                        snippet=_snippet(sentence),
                    )
                )

        if stripped.count("—") + len(re.findall(r"\s--\s", stripped)) > max_em_dashes:
            findings.append(
                Finding(
                    rule="em_dash_density",
                    severity="warning",
                    line=line_number,
                    message="Multiple em dashes in one line.",
                    snippet=_snippet(stripped),
                )
            )

    # Paragraph-level checks on prose text.
    prose_text = "\n".join(line for _, line in lines)
    paragraphs = [
        part.strip()
        for part in re.split(
            r"\n\s*\n|(?=\n(?:[-*]|\d+[.)])\s)",
            prose_text,
        )
        if part.strip()
    ]
    for index, paragraph in enumerate(paragraphs, start=1):
        sentence_count = len(_sentences(paragraph))
        if sentence_count > max_paragraph:
            findings.append(
                Finding(
                    rule="long_paragraph",
                    severity="warning",
                    line=None,
                    message=f"Paragraph {index} has {sentence_count} sentences (limit {max_paragraph}).",
                    snippet=_snippet(paragraph),
                )
            )

    # Multiple questions in a response.
    question_count = len(QUESTION_RE.findall(prose_text))
    if question_count > 3:
        findings.append(
            Finding(
                rule="multiple_questions",
                severity="warning",
                line=None,
                message=f"Response has {question_count} questions; keep the main ask clear.",
                snippet="",
            )
        )

    # Bold-label bullet lists: at least three short labelled items.
    labelled_bullets = 0
    for _, line in lines:
        if re.match(r"^\s*[-*]\s+\*\*[^*]+\*\*:", line):
            labelled_bullets += 1
    if labelled_bullets >= 3:
        findings.append(
            Finding(
                rule="bold_label_list",
                severity="warning",
                line=None,
                message=f"{labelled_bullets} bold-label bullets; prefer prose or one grouped list.",
                snippet="",
            )
        )

    # Sort by severity, then line, then rule.
    severity_order = {"high": 0, "warning": 1, "info": 2}
    findings.sort(
        key=lambda finding: (
            severity_order.get(finding.severity, 3),
            finding.line if finding.line is not None else 10**9,
            finding.rule,
        )
    )
    return findings


def _fail_level(findings: Iterable[Finding]) -> str:
    severities = {finding.severity for finding in findings}
    if "high" in severities:
        return "high"
    if "warning" in severities:
        return "warning"
    return "none"


def _markdown(text: str, findings: list[Finding]) -> str:
    level = _fail_level(findings)
    lines = [
        "# Language lint",
        "",
        f"**Status:** {level}",
        f"**Findings:** {len(findings)}",
        "",
    ]
    if not findings:
        lines.append("No high-severity or warning findings.")
        return "\n".join(lines)

    lines.extend(
        [
            "| Severity | Rule | Line | Message |",
            "| --- | --- | --- | --- |",
        ]
    )
    for finding in findings:
        snippet = finding.snippet.replace("|", "\\|")
        line = str(finding.line) if finding.line is not None else "-"
        lines.append(
            f"| {finding.severity} | {finding.rule} | {line} | {finding.message} |"
        )
    return "\n".join(lines)


def _json(findings: list[Finding]) -> str:
    return json.dumps(
        {
            "status": _fail_level(findings),
            "count": len(findings),
            "findings": [asdict(finding) for finding in findings],
        },
        indent=2,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Lint human-facing text for clarity and AI-slop patterns.")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--file", type=Path, help="Path to a text/markdown file.")
    source.add_argument("--stdin", action="store_true", help="Read text from stdin.")
    parser.add_argument("--format", choices=["json", "md"], default="json")
    parser.add_argument("--fail-on", choices=["none", "warning", "high"], default="high")
    parser.add_argument("--max-sentence", type=int, default=35)
    parser.add_argument("--max-paragraph", type=int, default=6)
    parser.add_argument("--max-em-dashes", type=int, default=3)
    args = parser.parse_args(argv)

    try:
        if args.file:
            text = args.file.read_text(encoding="utf-8")
        else:
            text = sys.stdin.read()
    except OSError as exc:
        print(f"text_lint: {exc}", file=sys.stderr)
        return 2

    findings = lint_text(
        text,
        max_sentence=args.max_sentence,
        max_paragraph=args.max_paragraph,
        max_em_dashes=args.max_em_dashes,
    )
    level = _fail_level(findings)

    if args.format == "json":
        print(_json(findings))
    else:
        print(_markdown(text, findings))

    if args.fail_on == "warning" and level == "warning":
        return 1
    if args.fail_on == "high" and level == "high":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
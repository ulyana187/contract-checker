"""Markdown report generation for the contract checker."""
from __future__ import annotations

from datetime import datetime, timezone

from checker import RISK_ORDER

DISCLAIMER = (
    'This report was produced by an automated rule-based pre-check. It is **not** '
    "legal advice and not a substitute for review by a qualified lawyer. Findings "
    'describe textual observations only; items marked "Requires manual review" '
    "could not be reliably determined automatically."
)


def build_report(doc, findings, source_path=None) -> str:
    counts = {level: 0 for level in ("High", "Medium", "Low", "Info")}
    for finding in findings:
        counts[finding.risk] = counts.get(finding.risk, 0) + 1

    lines = [
        "# Contract Pre-Check Report",
        "",
        f"- **Source file:** `{source_path or doc.source_name}`",
        f"- **Generated:** {datetime.now(timezone.utc):%Y-%m-%d %H:%M UTC}",
        "- **Engine:** rule-based preliminary checker (Python standard library only)",
        "",
        "## Summary",
        "",
        "| Risk level | Findings |",
        "|---|---:|",
    ]
    for level in ("High", "Medium", "Low", "Info"):
        lines.append(f"| {level} | {counts.get(level, 0)} |")
    lines.append(f"| **Total** | **{len(findings)}** |")
    lines.append("")

    if not findings:
        lines.append("No findings produced by the current rule set.")
        lines.append("")

    lines.append("## Findings")
    lines.append("")
    for i, finding in enumerate(
        sorted(findings, key=lambda f: -RISK_ORDER.get(f.risk, 0)), 1
    ):
        review = "Yes" if finding.requires_manual_review else "No"
        lines.append(f"### {i}. [{finding.risk.upper()}] {finding.rule_id} — {finding.issue_type}")
        lines.append("")
        lines.append(f"- **Clause / section:** {finding.clause}")
        lines.append(f'- **Fragment:** "{finding.snippet}"')
        lines.append(f"- **Problem type:** {finding.issue_type}")
        lines.append(f"- **Risk level:** {finding.risk}")
        lines.append(f"- **Requires manual review:** {review}")
        lines.append(f"- **Explanation:** {finding.explanation}")
        lines.append("")

    lines.append("## Disclaimer")
    lines.append("")
    lines.append(DISCLAIMER)
    lines.append("")
    return "\n".join(lines)

"""Human-friendly exports of a validated report: Markdown summary and CSV."""

from __future__ import annotations

import csv
import io
from typing import Any

_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def csv_safe(value: Any) -> str:
    """Neutralise spreadsheet formula injection (cells starting with = + - @)."""
    text = "" if value is None else str(value)
    return "'" + text if text.startswith(_FORMULA_PREFIXES) else text


def sentiment_csv(report: dict[str, Any]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["state", "sentiment", "confidence", "supporting_source_ids", "limitations"])
    for row in report["sentiment_summary"]["state_wise_sentiment"]:
        writer.writerow(
            [
                csv_safe(row["state"]),
                csv_safe(row["sentiment"]),
                csv_safe(row["confidence"]),
                csv_safe("; ".join(row["supporting_source_ids"])),
                csv_safe(row["limitations"]),
            ]
        )
    return buf.getvalue()


def summary_markdown(report: dict[str, Any]) -> str:
    findings = report["overall_findings"]
    sentiment = report["sentiment_summary"]
    lines = [
        f"# {report['festival']} - evidence summary",
        "",
        f"Analysis date: {report['analysis_date']}  ",
        f"Overall sentiment: **{sentiment['overall_sentiment']}** "
        f"(confidence: {findings['overall_confidence']})",
        "",
        findings["summary"],
        "",
        "## Festival dates",
        "",
        "| State | Festival | Date | Verification |",
        "| --- | --- | --- | --- |",
    ]
    for d in report["festival_dates"]:
        lines.append(
            f"| {d['state']} | {d['festival']} | {d['date']} | {d['verification_status']} |"
        )
    lines += ["", "## Strongest verified findings", ""]
    lines += [f"- {x}" for x in findings["strongest_verified_findings"]]
    lines += ["", "## Insufficient evidence", ""]
    lines += [f"- {x}" for x in findings["insufficient_evidence_areas"]]
    lines += ["", "## Limitations", ""]
    lines += [f"- {x}" for x in report["limitations"]]
    return "\n".join(lines) + "\n"

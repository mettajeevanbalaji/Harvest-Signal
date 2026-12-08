"""Provenance checks on top of the schema: do the citations actually exist?"""

from __future__ import annotations

from typing import Any

from .config import TARGET_STATES
from .errors import ReportValidationError
from .evidence import source_ids
from .schema import schema_problems

# Keys that hold lists of source IDs anywhere in the report.
SOURCE_ID_KEYS = (
    "source_ids",
    "relevant_source_ids",
    "evidence_source_ids",
    "supporting_source_ids",
)
# Sections whose citations must point at real evidence.
SOURCE_REF_SECTIONS = (
    "festival_dates",
    "business_regions",
    "state_wise_analysis",
    "cultural_insights",
    "historical_comparison",
    "2027_outlook",
    "sentiment_summary",
)


def _collect_refs(obj: Any, found: set[str]) -> None:
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key in SOURCE_ID_KEYS and isinstance(value, list):
                found.update(str(v) for v in value)
            else:
                _collect_refs(value, found)
    elif isinstance(obj, list):
        for item in obj:
            _collect_refs(item, found)


def find_problems(data: dict[str, Any], evidence: list[dict[str, Any]]) -> list[str]:
    """Return every problem found (empty list = valid)."""
    problems = schema_problems(data)
    if problems:
        return problems  # cross-checks below assume a well-formed report

    if not set(TARGET_STATES).issubset(data["target_states"]):
        problems.append("One or more target states are missing from target_states.")

    returned = {item["state"] for item in data["state_wise_analysis"]}
    if set(TARGET_STATES) - returned:
        problems.append(
            f"Missing states in state_wise_analysis: {sorted(set(TARGET_STATES) - returned)}"
        )

    sentiment_states = {i["state"] for i in data["sentiment_summary"]["state_wise_sentiment"]}
    if set(TARGET_STATES) - sentiment_states:
        problems.append(
            "Missing states in state_wise_sentiment: "
            f"{sorted(set(TARGET_STATES) - sentiment_states)}"
        )

    valid_ids = source_ids(evidence)

    referenced: set[str] = set()
    for name in SOURCE_REF_SECTIONS:
        _collect_refs(data[name], referenced)
    unknown = referenced - valid_ids
    if unknown:
        problems.append("Invalid source IDs found: " + ", ".join(sorted(unknown)))

    audited = [str(i["source_id"]) for i in data["source_quality_assessment"]]
    if len(audited) != len(set(audited)):
        problems.append("Duplicate source IDs in source assessment.")
    audited_set = set(audited)
    if valid_ids - audited_set:
        problems.append("Sources not assessed: " + ", ".join(sorted(valid_ids - audited_set)))
    if audited_set - valid_ids:
        problems.append(
            "Unknown sources in source assessment: " + ", ".join(sorted(audited_set - valid_ids))
        )

    return problems


def validate_output(data: dict[str, Any], evidence: list[dict[str, Any]]) -> None:
    """Raise ``ReportValidationError`` listing all problems, or return quietly."""
    problems = find_problems(data, evidence)
    if problems:
        raise ReportValidationError(problems)

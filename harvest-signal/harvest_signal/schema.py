"""Pydantic models describing the report the model must return."""

from __future__ import annotations

from datetime import date
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

VerificationStatus = Literal[
    "Official Government Confirmation",
    "Supported by Panchang/Almanac",
    "Supported by Secondary Sources",
    "Requires Primary-Source Verification",
    "Insufficient Evidence",
]
Sentiment = Literal["Positive", "Negative", "Neutral", "Mixed", "Insufficient Evidence"]
Confidence = Literal["High", "Medium", "Low"]
Reliability = Literal["High", "Medium", "Low", "Not Relevant"]
SourceType = Literal[
    "Official government source",
    "Official tourism source",
    "Official agricultural/market source",
    "Established news organization",
    "Panchang/almanac",
    "Academic/research source",
    "Commercial website",
    "Blog",
    "Social media",
    "Other",
]


class _Model(BaseModel):
    # Extra keys from the model are tolerated; missing or mistyped ones are not.
    model_config = ConfigDict(extra="allow", populate_by_name=True)


class FestivalDate(_Model):
    state: str
    festival: str
    date: str
    evidence_source_ids: list[str]
    verification_status: VerificationStatus
    explanation: str


class BusinessRegion(_Model):
    region_name: str
    state: str
    supporting_source_ids: list[str]
    evidence_classification: str
    confidence: Confidence
    limitations: str


class StateAnalysis(_Model):
    state: str
    major_festival_traditions: str
    important_celebrations: str
    traditional_foods: str
    agricultural_connections: str
    local_cultural_activities: str
    relevant_source_ids: list[str]
    evidence_limitations: str


class CulturalInsight(_Model):
    category: str
    description: str


class StateSentiment(_Model):
    state: str
    sentiment: Sentiment
    confidence: Confidence
    supporting_source_ids: list[str]
    evidence_explanation: str
    limitations: str


class SentimentSummary(_Model):
    overall_sentiment: Sentiment
    overall_confidence: Confidence
    state_wise_sentiment: list[StateSentiment]


class HistoricalComparison(_Model):
    statistic: str
    geographical_coverage: str
    year: str
    supporting_source_ids: list[str]
    distinctions: str


class Outlook(_Model):
    state: str
    sector: str
    observation: str
    supporting_source_ids: list[str]
    confidence: Confidence
    explanation: str
    limitations: str


class SourceAssessment(_Model):
    source_id: str
    title: str
    publisher: str
    source_type: SourceType
    relevant_state: str
    relevance: str
    reliability: Reliability
    supported_claims: list[str]
    limitations: str


class OverallFindings(_Model):
    summary: str
    strongest_verified_findings: list[str]
    insufficient_evidence_areas: list[str]
    overall_confidence: Confidence


class Report(_Model):
    analysis_date: str
    festival: str
    target_states: list[str]
    festival_dates: list[FestivalDate]
    business_regions: list[BusinessRegion]
    state_wise_analysis: list[StateAnalysis]
    cultural_insights: list[CulturalInsight]
    sentiment_summary: SentimentSummary
    historical_comparison: list[HistoricalComparison]
    outlook_2027: list[Outlook] = Field(alias="2027_outlook")
    source_quality_assessment: list[SourceAssessment]
    limitations: list[str]
    overall_findings: OverallFindings

    @field_validator("analysis_date")
    @classmethod
    def _iso_date(cls, value: str) -> str:
        try:
            date.fromisoformat(value)
        except ValueError as exc:
            raise ValueError(f"must be an ISO date (YYYY-MM-DD), got {value!r}") from exc
        return value


def schema_problems(data: Any, limit: int = 25) -> list[str]:
    """Return human-readable schema problems (empty list = valid shape)."""
    if not isinstance(data, dict):
        return ["Report must be a JSON object."]
    try:
        Report.model_validate(data)
    except ValidationError as exc:
        problems = [f"{'.'.join(str(p) for p in err['loc'])}: {err['msg']}" for err in exc.errors()]
        if len(problems) > limit:
            problems = problems[:limit] + [f"... and {len(problems) - limit} more"]
        return problems
    return []

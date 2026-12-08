"""End-to-end orchestration: evidence -> chain -> Gemini -> validated report."""

from __future__ import annotations

import json
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel

from .chain import build_chain, build_model
from .config import Settings
from .errors import RETRYABLE, EvidenceError, HarvestError, ModelOutputError, ProviderError
from .evidence import load_evidence, prepare_evidence
from .export import sentiment_csv, summary_markdown
from .io_utils import atomic_write_text, read_text_bounded, redact
from .parser import parse_response
from .validate import validate_output


def _publish(settings: Settings, data: dict[str, Any]) -> None:
    """Write the report and its exports. Called only after validation passes."""
    atomic_write_text(settings.report_path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    atomic_write_text(settings.summary_path, summary_markdown(data))
    atomic_write_text(settings.matrix_path, sentiment_csv(data))


def _check(settings: Settings, raw_text: str, evidence: list[dict]) -> dict[str, Any]:
    data = parse_response(raw_text)
    validate_output(data, evidence)
    _publish(settings, data)
    print(f"Validated. Report saved: {settings.report_path}")
    return data


def run_analysis(settings: Settings, model: BaseChatModel | None = None) -> dict[str, Any]:
    """Ask Gemini to analyse the saved evidence; retry on unusable output."""
    evidence = load_evidence(settings.evidence_path)
    print(f"Evidence loaded: {len(evidence)} sources")

    chain = build_chain(model or build_model(settings))
    inputs = {
        "evidence": prepare_evidence(evidence),
        "analysis_date": settings.analysis_date,
        "festival": settings.festival,
    }

    last_error: HarvestError | None = None
    for attempt in range(1, settings.attempts + 1):
        print(f"Attempt {attempt}/{settings.attempts}: asking Gemini (may take minutes)...")
        try:
            raw_text = chain.invoke(inputs)
        except Exception as exc:  # noqa: BLE001 - provider SDKs raise many types
            # Never let an SDK message leak the API key into logs.
            raise ProviderError(
                f"Gemini request failed ({type(exc).__name__}): "
                f"{redact(str(exc), settings.secret_value())}"
            ) from None

        atomic_write_text(settings.raw_path, raw_text)
        print(f"Raw response saved: {settings.raw_path}")
        try:
            return _check(settings, raw_text, evidence)
        except RETRYABLE as exc:
            last_error = exc
            failed = settings.raw_path.with_name(f"gemini_raw_failed_{attempt}.txt")
            atomic_write_text(failed, raw_text)
            print(f"Attempt {attempt} rejected: {exc}\n  (saved as {failed.name})")

    raise ModelOutputError(f"All {settings.attempts} attempts failed. Last error: {last_error}")


def reparse_saved_response(settings: Settings) -> dict[str, Any]:
    """Re-run parsing + validation on ``gemini_raw.txt`` (no API call)."""
    evidence = load_evidence(settings.evidence_path)
    try:
        raw_text = read_text_bounded(settings.raw_path)
    except OSError as exc:
        raise EvidenceError(f"Cannot read {settings.raw_path.name}: {exc}") from exc
    return _check(settings, raw_text, evidence)


def load_report(settings: Settings) -> dict[str, Any]:
    try:
        data = json.loads(read_text_bounded(settings.report_path))
    except (OSError, ValueError) as exc:
        raise EvidenceError(f"Cannot read {settings.report_path.name}: {exc}") from exc
    return data


def validate_saved_output(settings: Settings) -> dict[str, Any]:
    """Validate ``harvest_report.json`` against the evidence file."""
    data = load_report(settings)
    validate_output(data, load_evidence(settings.evidence_path))
    return data


def export_saved_report(settings: Settings) -> dict[str, Any]:
    """Validate then regenerate the Markdown summary and CSV."""
    data = validate_saved_output(settings)
    _publish(settings, data)
    return data


def summarize(data: dict[str, Any]) -> dict[str, int]:
    return {
        "business_regions": len(data.get("business_regions", [])),
        "states_analyzed": len(data.get("state_wise_analysis", [])),
        "sources_assessed": len(data.get("source_quality_assessment", [])),
    }

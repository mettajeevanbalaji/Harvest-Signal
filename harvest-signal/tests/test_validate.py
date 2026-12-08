import copy

import pytest

from harvest_signal.errors import ReportValidationError
from harvest_signal.validate import find_problems, validate_output


def test_shipped_report_is_valid(report, evidence):
    validate_output(report, evidence)


def test_missing_key(report, evidence):
    del report["limitations"]
    assert any("limitations" in p for p in find_problems(report, evidence))


def test_non_object_report(evidence):
    assert find_problems([], evidence) == ["Report must be a JSON object."]


def test_bad_analysis_date(report, evidence):
    report["analysis_date"] = "2026-12-06s"  # the typo seen in the original run
    assert any("analysis_date" in p for p in find_problems(report, evidence))


def test_invalid_enum_value(report, evidence):
    report["sentiment_summary"]["overall_sentiment"] = "Very Happy"
    assert any("overall_sentiment" in p for p in find_problems(report, evidence))


def test_missing_state(report, evidence):
    report["state_wise_analysis"] = [
        s for s in report["state_wise_analysis"] if s["state"] != "Kerala"
    ]
    assert any("Kerala" in p for p in find_problems(report, evidence))


def test_invented_source_id(report, evidence):
    report["festival_dates"][0]["evidence_source_ids"].append("S999")
    assert any("S999" in p for p in find_problems(report, evidence))


def test_source_ids_must_be_array(report, evidence):
    report["festival_dates"][0]["evidence_source_ids"] = "S3"
    assert any("evidence_source_ids" in p for p in find_problems(report, evidence))


def test_unassessed_source(report, evidence):
    report["source_quality_assessment"].pop()
    assert any("not assessed" in p for p in find_problems(report, evidence))


def test_duplicate_audit_entry(report, evidence):
    report["source_quality_assessment"].append(
        copy.deepcopy(report["source_quality_assessment"][0])
    )
    assert any("Duplicate" in p for p in find_problems(report, evidence))


def test_validate_output_raises_with_all_problems(report, evidence):
    report["festival_dates"][0]["evidence_source_ids"].append("S999")
    report["source_quality_assessment"].pop()
    with pytest.raises(ReportValidationError) as exc:
        validate_output(report, evidence)
    assert "S999" in str(exc.value) and len(exc.value.problems) == 2

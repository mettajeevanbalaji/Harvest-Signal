"""Pipeline tests using LangChain's fake chat model - no key or network needed."""

import json
import shutil

import pytest
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from harvest_signal.config import Settings
from harvest_signal.errors import ModelOutputError, ProviderError
from harvest_signal.pipeline import (
    export_saved_report,
    reparse_saved_response,
    run_analysis,
    validate_saved_output,
)
from tests.conftest import DATA

GOOD = (DATA / "harvest_report.json").read_text(encoding="utf-8")


def _settings(tmp_path, **kw):
    shutil.copy(DATA / "source_evidence.json", tmp_path)
    return Settings(data_dir=tmp_path, analysis_date="2026-12-08", **kw)


def _fake(*texts):
    return GenericFakeChatModel(messages=iter([AIMessage(content=t) for t in texts]))


def test_run_saves_raw_report_and_exports(tmp_path):
    s = _settings(tmp_path)
    data = run_analysis(s, model=_fake("```json\n" + GOOD + "\n```"))
    assert json.loads(s.report_path.read_text(encoding="utf-8")) == data
    assert s.raw_path.exists()
    assert "evidence summary" in s.summary_path.read_text(encoding="utf-8")
    assert s.matrix_path.read_text(encoding="utf-8").startswith("state,sentiment")


def test_retries_after_invalid_json(tmp_path):
    s = _settings(tmp_path)
    run_analysis(s, model=_fake('{"a": 1,}', GOOD))
    assert s.report_path.exists()
    assert (tmp_path / "gemini_raw_failed_1.txt").exists()


def test_gives_up_after_all_attempts_and_writes_no_report(tmp_path):
    s = _settings(tmp_path, attempts=2)
    with pytest.raises(ModelOutputError, match="All 2 attempts failed"):
        run_analysis(s, model=_fake('{"analysis_date": "x"}', "not json"))
    assert s.raw_path.exists() and not s.report_path.exists()


def test_provider_failure_is_wrapped_and_key_is_redacted(tmp_path):
    s = _settings(tmp_path, google_api_key="AIzaSyFAKEKEYFAKEKEYFAKEKEY123456")

    def boom(_):
        raise RuntimeError("401 bad key AIzaSyFAKEKEYFAKEKEYFAKEKEY123456")

    with pytest.raises(ProviderError) as exc:
        run_analysis(s, model=RunnableLambda(boom))
    assert "AIza" not in str(exc.value) and "[REDACTED]" in str(exc.value)


def test_failed_run_keeps_previous_report(tmp_path):
    s = _settings(tmp_path, attempts=1)
    s.report_path.write_text("PREVIOUS", encoding="utf-8")
    with pytest.raises(ModelOutputError):
        run_analysis(s, model=_fake("garbage"))
    assert s.report_path.read_text(encoding="utf-8") == "PREVIOUS"


def test_reparse_validate_and_export_offline(tmp_path):
    s = _settings(tmp_path)
    s.raw_path.write_text(GOOD, encoding="utf-8")
    reparse_saved_response(s)
    validate_saved_output(s)
    s.summary_path.unlink()
    export_saved_report(s)
    assert s.summary_path.exists()

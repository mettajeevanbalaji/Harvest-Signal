import pytest

from harvest_signal.errors import ModelOutputError
from harvest_signal.parser import extract_json_text, parse_response
from tests.conftest import DATA


def test_plain_json():
    assert parse_response('{"a": 1}') == {"a": 1}


def test_markdown_fences_are_stripped():
    assert parse_response('```json\n{"a": 1}\n```') == {"a": 1}


def test_text_around_object_is_ignored():
    assert parse_response('Here you go: {"a": {"b": 2}} thanks') == {"a": {"b": 2}}


def test_braces_inside_strings_do_not_break_extraction():
    raw = '{"a": "closing } brace and \\" quote", "b": 2}'
    assert parse_response(raw)["b"] == 2


def test_no_object_raises():
    with pytest.raises(ModelOutputError, match="No JSON object"):
        extract_json_text("nothing here")


def test_truncated_json_raises():
    with pytest.raises(ModelOutputError, match="incomplete"):
        extract_json_text('{"a": [1, 2')


def test_invalid_json_raises():
    with pytest.raises(ModelOutputError, match="Invalid JSON"):
        extract_json_text('{"a": 1,}')


def test_saved_gemini_response_parses():
    raw = (DATA / "gemini_raw.txt").read_text(encoding="utf-8")
    assert "festival_dates" in parse_response(raw)

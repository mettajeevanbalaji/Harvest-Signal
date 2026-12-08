from harvest_signal.prompt import build_prompt


def test_all_placeholders_are_filled():
    prompt = build_prompt('[{"source_id": "S1"}]', "2026-12-08", "Sankranti/Pongal 2027")
    assert "__ANALYSIS_DATE__" not in prompt
    assert "__FESTIVAL__" not in prompt
    assert "__EVIDENCE__" not in prompt
    assert "2026-12-08" in prompt
    assert '"source_id": "S1"' in prompt


def test_json_schema_braces_are_single():
    prompt = build_prompt("[]", "2026-12-08", "F")
    assert '"festival_dates": []' in prompt
    assert "{{" not in prompt

import pytest

from harvest_signal.config import Settings
from harvest_signal.export import csv_safe, sentiment_csv, summary_markdown
from harvest_signal.io_utils import atomic_write_text, read_text_bounded, redact


def test_redact_removes_explicit_secret_and_key_shaped_strings():
    text = "key=hunter2secret and AIzaSyABCDEFGHIJKLMNOPQRSTUV"
    out = redact(text, "hunter2secret")
    assert "hunter2secret" not in out and "AIza" not in out


def test_api_key_is_masked_in_repr():
    s = Settings(google_api_key="AIzaSyABCDEFGHIJKLMNOPQRSTUV")
    assert "AIza" not in repr(s) and "AIza" not in str(s.google_api_key)
    assert s.secret_value() == "AIzaSyABCDEFGHIJKLMNOPQRSTUV"


def test_atomic_write_replaces_and_leaves_no_temp_files(tmp_path):
    target = tmp_path / "r.json"
    atomic_write_text(target, "one")
    atomic_write_text(target, "two")
    assert target.read_text() == "two"
    assert [p.name for p in tmp_path.iterdir()] == ["r.json"]


def test_atomic_write_failure_keeps_old_file(tmp_path, monkeypatch):
    target = tmp_path / "r.json"
    atomic_write_text(target, "old")

    def fail(*a, **k):
        raise OSError("disk full")

    monkeypatch.setattr("harvest_signal.io_utils.os.replace", fail)
    with pytest.raises(OSError):
        atomic_write_text(target, "new")
    assert target.read_text() == "old"
    assert [p.name for p in tmp_path.iterdir()] == ["r.json"]


def test_read_text_bounded_rejects_large_files(tmp_path):
    p = tmp_path / "big.txt"
    p.write_text("x" * 100)
    with pytest.raises(ValueError, match="limit"):
        read_text_bounded(p, max_bytes=10)


@pytest.mark.parametrize("cell", ["=1+1", "+cmd", "-2", "@SUM(A1)"])
def test_csv_formula_injection_is_neutralised(cell):
    assert csv_safe(cell).startswith("'")


def test_csv_and_summary_from_shipped_report(report):
    csv_text = sentiment_csv(report)
    assert csv_text.count("\n") == 6  # header + 5 states
    assert "Karnataka" in csv_text
    assert "## Festival dates" in summary_markdown(report)

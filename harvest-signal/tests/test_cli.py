from harvest_signal.cli import main


def test_validate_command_succeeds(capsys):
    assert main(["validate"]) == 0
    assert "is valid" in capsys.readouterr().out


def test_run_without_api_key_fails_cleanly(monkeypatch, capsys):
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setattr("harvest_signal.config.load_dotenv", lambda *a, **k: False)
    assert main(["run"]) == 1
    assert "GOOGLE_API_KEY is missing" in capsys.readouterr().err

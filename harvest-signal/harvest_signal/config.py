"""Central configuration: paths, model name, constants."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from dotenv import load_dotenv
from pydantic import SecretStr

PROJECT_ROOT = Path(__file__).resolve().parent.parent

FESTIVAL = "Sankranti/Pongal 2027"
DEFAULT_MODEL = "gemini-3.5-flash-lite"

TARGET_STATES = (
    "Andhra Pradesh",
    "Telangana",
    "Tamil Nadu",
    "Kerala",
    "Karnataka",
)

# Characters of each source's text sent to the model.
MAX_CONTENT_CHARS = 2500


@dataclass
class Settings:
    """Runtime settings. Paths default to the repository's ``data/`` folder."""

    data_dir: Path = PROJECT_ROOT / "data"
    model_name: str = DEFAULT_MODEL
    festival: str = FESTIVAL
    analysis_date: str = field(default_factory=lambda: date.today().isoformat())
    max_retries: int = 2  # transport-level retries inside the Gemini client
    attempts: int = 3  # re-asks when output is invalid JSON or fails validation
    timeout: int = 180
    # SecretStr: masked in repr/logs; call .get_secret_value() only at the client.
    google_api_key: SecretStr | None = field(default=None, repr=False)

    def __post_init__(self) -> None:
        self.data_dir = Path(self.data_dir)
        if isinstance(self.google_api_key, str):
            self.google_api_key = SecretStr(self.google_api_key)

    @property
    def evidence_path(self) -> Path:
        return self.data_dir / "source_evidence.json"

    @property
    def raw_path(self) -> Path:
        return self.data_dir / "gemini_raw.txt"

    @property
    def report_path(self) -> Path:
        return self.data_dir / "harvest_report.json"

    @property
    def summary_path(self) -> Path:
        return self.data_dir / "harvest_summary.md"

    @property
    def matrix_path(self) -> Path:
        return self.data_dir / "state_sentiment.csv"

    def secret_value(self) -> str | None:
        return self.google_api_key.get_secret_value() if self.google_api_key else None


def load_settings(**overrides) -> Settings:
    """Load ``.env`` and build Settings. The key is optional here so offline
    commands (validate, tests, dashboard) never need one."""
    load_dotenv(PROJECT_ROOT / ".env")
    settings = Settings(**overrides)
    if settings.google_api_key is None:
        key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        if key:
            settings.google_api_key = SecretStr(key.strip())
    return settings

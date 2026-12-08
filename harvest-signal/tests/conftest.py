import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


@pytest.fixture(scope="session")
def evidence():
    from harvest_signal.evidence import load_evidence

    return load_evidence(DATA / "source_evidence.json")


@pytest.fixture()
def report():
    return json.loads((DATA / "harvest_report.json").read_text(encoding="utf-8"))

"""Load and prepare the saved research evidence (no web searches here)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .config import MAX_CONTENT_CHARS
from .errors import EvidenceError
from .io_utils import read_text_bounded, strip_control_chars


def load_evidence(path: Path) -> list[dict[str, Any]]:
    """Read the evidence list and make sure every record has a unique ``source_id``."""
    path = Path(path)
    if not path.exists():
        raise EvidenceError(
            f"{path.name} was not found at {path}. "
            "Place the saved Tavily evidence in the data/ folder."
        )

    try:
        evidence = json.loads(read_text_bounded(path))
    except (OSError, ValueError) as exc:  # JSONDecodeError is a ValueError
        raise EvidenceError(f"Could not read {path.name}: {exc}") from exc

    if not isinstance(evidence, list) or not evidence:
        raise EvidenceError(f"{path.name} is empty or not a JSON array.")

    seen: set[str] = set()
    for index, source in enumerate(evidence, start=1):
        if not isinstance(source, dict):
            raise EvidenceError(f"Invalid source record at position {index}.")
        if not source.get("source_id"):
            source["source_id"] = f"S{index}"
        sid = str(source["source_id"])
        if sid in seen:
            raise EvidenceError(f"Duplicate source_id in evidence: {sid}")
        seen.add(sid)

    return evidence


def _safe_url(url: Any) -> str | None:
    """Keep only http(s) URLs; drop javascript:, file:, data: and the like."""
    if not isinstance(url, str):
        return None
    return url if urlparse(url).scheme in ("http", "https") else None


def _clean_text(text: Any, max_chars: int) -> str:
    text = strip_control_chars(str(text or ""))[:max_chars]
    # Stop page text from closing the <evidence> wrapper in the prompt.
    return text.replace("</evidence", "< /evidence")


def prepare_evidence(evidence: list[dict[str, Any]], max_chars: int = MAX_CONTENT_CHARS) -> str:
    """Serialise evidence for the prompt: sanitised, truncated, JSON-escaped."""
    prepared = [
        {
            "source_id": str(s.get("source_id")),
            "title": _clean_text(s.get("title"), 300),
            "url": _safe_url(s.get("url")),
            "published_date": s.get("published_date"),
            "score": s.get("score"),
            "search_matches": s.get("search_matches", []),
            "content": _clean_text(s.get("content"), max_chars),
        }
        for s in evidence
    ]
    return json.dumps(prepared, indent=2, ensure_ascii=False)


def source_ids(evidence: list[dict[str, Any]]) -> set[str]:
    return {str(s["source_id"]) for s in evidence if s.get("source_id")}

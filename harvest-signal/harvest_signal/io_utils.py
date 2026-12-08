"""Safe file helpers: bounded reads, atomic writes, secret redaction."""

from __future__ import annotations

import os
import re
import tempfile
from pathlib import Path

MAX_JSON_BYTES = 25 * 1024 * 1024  # evidence / report files
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def read_text_bounded(path: Path, max_bytes: int = MAX_JSON_BYTES) -> str:
    """Read a UTF-8 text file, refusing anything larger than ``max_bytes``."""
    size = path.stat().st_size
    if size > max_bytes:
        raise ValueError(f"{path.name} is {size:,} bytes; limit is {max_bytes:,}.")
    return path.read_text(encoding="utf-8")


def atomic_write_text(path: Path, text: str) -> None:
    """Write via a temp file + ``os.replace`` so a crash never leaves a
    half-written (corrupt) report behind."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def redact(text: str, *secrets: str | None) -> str:
    """Remove secrets (and anything shaped like a Google API key) from text."""
    for secret in secrets:
        if secret:
            text = text.replace(secret, "[REDACTED]")
    return re.sub(r"AIza[0-9A-Za-z_\-]{20,}", "[REDACTED]", text)


def strip_control_chars(text: str) -> str:
    return _CONTROL.sub("", text)

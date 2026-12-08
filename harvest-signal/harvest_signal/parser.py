"""Turn raw model text into a validated JSON object."""

from __future__ import annotations

import json
import re
from typing import Any

from .errors import ModelOutputError


def extract_json_text(raw_text: str) -> str:
    """Return the first complete JSON object found in ``raw_text``.

    Handles Markdown code fences and stray text around the object, and
    respects braces that appear inside quoted strings.
    """
    text = raw_text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)

    start = text.find("{")
    if start == -1:
        raise ModelOutputError("No JSON object found in model response.")

    depth = 0
    in_string = False
    escaped = False
    end = -1

    for i in range(start, len(text)):
        char = text[i]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                end = i
                break

    if end == -1:
        raise ModelOutputError("Model returned incomplete JSON (output may have been cut off).")

    json_text = text[start : end + 1]
    try:
        json.loads(json_text)
    except json.JSONDecodeError as error:
        raise ModelOutputError(f"Invalid JSON returned by model: {error}.") from error
    return json_text


def parse_response(raw_text: str) -> dict[str, Any]:
    """Extract and decode the JSON object; must be an object, not a list."""
    data = json.loads(extract_json_text(raw_text))
    if not isinstance(data, dict):
        raise ModelOutputError("Model output must be a JSON object.")
    return data

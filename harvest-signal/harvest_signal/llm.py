"""Gemini client wrapper (LangChain)."""

from __future__ import annotations

from typing import Any

from .config import Settings


def build_llm(settings: Settings):
    """Create the ChatGoogleGenerativeAI client. Imported lazily so offline
    commands and tests do not need the dependency or an API key."""
    if not settings.google_api_key:
        raise EnvironmentError(
            "GOOGLE_API_KEY is missing. Copy examples/.env.example to .env "
            "in the project root and add your key."
        )

    from langchain_google_genai import ChatGoogleGenerativeAI

    return ChatGoogleGenerativeAI(
        model=settings.model_name,
        google_api_key=settings.google_api_key,
        max_retries=settings.max_retries,
        timeout=settings.timeout,
        temperature=0,
        response_mime_type="application/json",  # ask Gemini for strict JSON
    )


def response_to_text(content: Any) -> str:
    """Flatten ``AIMessage.content`` (str, or list of parts) into plain text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for part in content:
            if isinstance(part, dict):
                parts.append(str(part.get("text", "")))
            else:
                parts.append(str(part))
        return "\n".join(parts)
    return str(content)

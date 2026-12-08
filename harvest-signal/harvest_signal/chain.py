"""LangChain pieces: chat model, prompt template, and the LCEL chain."""

from __future__ import annotations

from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import SystemMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import Runnable

from .config import Settings
from .errors import ConfigError
from .prompt import HUMAN_TEMPLATE, SYSTEM_PROMPT


def build_model(settings: Settings) -> BaseChatModel:
    """Create the Gemini chat model. Imported lazily so offline commands and
    tests need neither the Google package nor an API key."""
    key = settings.google_api_key
    if key is None:
        raise ConfigError(
            "GOOGLE_API_KEY is missing. Create a .env file in the project root "
            "(see examples/.env.example) or set the environment variable."
        )

    from langchain_google_genai import ChatGoogleGenerativeAI

    return ChatGoogleGenerativeAI(
        model=settings.model_name,
        google_api_key=key,  # SecretStr, never a plain string in our code
        temperature=0,
        max_retries=settings.max_retries,
        timeout=settings.timeout,
        response_mime_type="application/json",  # ask Gemini for strict JSON
    )


def build_prompt_template() -> ChatPromptTemplate:
    """System rules (a literal SystemMessage, so JSON braces are safe) plus a
    human message carrying the date, festival and untrusted evidence."""
    return ChatPromptTemplate.from_messages(
        [SystemMessage(content=SYSTEM_PROMPT), ("human", HUMAN_TEMPLATE)]
    )


def build_chain(model: BaseChatModel) -> Runnable[dict[str, Any], str]:
    """prompt | model | text. Parsing and validation happen afterwards so the
    raw answer can always be saved and retried."""
    return build_prompt_template() | model | StrOutputParser()

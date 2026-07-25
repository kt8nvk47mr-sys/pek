"""Lazy singleton OpenAI client with configurable retry, timeout, and model."""
import os
from typing import Optional

import openai
from openai import OpenAI


_client: Optional[OpenAI] = None


def get_client(
    api_key: Optional[str] = None,
    timeout: float = 30.0,
    max_retries: int = 2,
) -> OpenAI:
    """Return a shared OpenAI client. Creates on first call."""
    global _client
    if _client is None:
        _client = OpenAI(
            api_key=api_key or os.getenv("OPENAI_API_KEY"),
            timeout=timeout,
            max_retries=max_retries,
        )
    return _client


def get_model() -> str:
    """Default model for completions."""
    return os.getenv("OPENAI_MODEL", "gpt-4o")


def reset_client() -> None:
    """Reset singleton (for tests)."""
    global _client
    _client = None

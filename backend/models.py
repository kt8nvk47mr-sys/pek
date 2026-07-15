"""Pydantic модели для API."""
from typing import Optional

from pydantic import BaseModel


class ChatRequest(BaseModel):
    question: str
    model: str = "gpt-4o"


class ChatResponse(BaseModel):
    sql: Optional[str] = None
    answer: str
    data: Optional[list[dict]] = None
    error: Optional[str] = None

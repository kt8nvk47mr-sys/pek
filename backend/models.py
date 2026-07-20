"""Pydantic модели для API."""
from typing import Literal, Optional

from pydantic import BaseModel, Field

ALLOWED_MODELS = ("gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo")


class ChatRequest(BaseModel):
    question: str = Field(..., max_length=4000)
    model: Literal["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo"] = "gpt-4o"


class NavigationLink(BaseModel):
    path: str
    label: str


class ChatResponse(BaseModel):
    sql: Optional[str] = None
    answer: str
    data: Optional[list[dict]] = None
    error: Optional[str] = None
    navigation: Optional[list[NavigationLink]] = None

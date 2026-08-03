"""Pydantic модели для API."""
from typing import Optional

from pydantic import BaseModel, Field

ALLOWED_MODELS = ("gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo")


class ChatRequest(BaseModel):
    question: str = Field(..., max_length=4000)
    model: str = Field(default="gpt-4o", max_length=100)


class NavigationLink(BaseModel):
    path: str
    label: str


class ChatResponse(BaseModel):
    sql: Optional[str] = None
    answer: str
    data: Optional[list[dict]] = None
    error: Optional[str] = None
    navigation: Optional[list[NavigationLink]] = None


# === Auth ===

class AuthRequest(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    username: str
    role: str
    display_name: str


class AuthResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
    user: UserResponse


# === Chat History ===

class ChatHistorySession(BaseModel):
    id: str
    title: str | None = None
    created_at: str
    updated_at: str


class ChatHistoryList(BaseModel):
    sessions: list[ChatHistorySession]


class ChatHistoryMessage(BaseModel):
    role: str
    content: str
    sql: str | None = None
    data: list[dict] | None = None
    navigation: list[dict] | None = None

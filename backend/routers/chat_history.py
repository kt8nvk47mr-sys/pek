"""Chat history router: серверная персистентная история чата."""
import sqlite3
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException

from ..models import ChatHistorySession, ChatHistoryMessage, ChatHistoryList
from ..services.db import get_conn
from ..routers.auth import current_user_if_required

router = APIRouter(dependencies=[Depends(current_user_if_required)])


def _ensure_table(conn: sqlite3.Connection):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS chat_sessions (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            title TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
            content TEXT NOT NULL,
            sql TEXT,
            data TEXT,
            navigation TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (session_id) REFERENCES chat_sessions(id) ON DELETE CASCADE
        )
    """)
    conn.commit()


@router.get("/sessions", response_model=ChatHistoryList)
def list_sessions(user: dict = Depends(current_user_if_required)):
    with get_conn() as conn:
        _ensure_table(conn)
        rows = conn.execute(
            "SELECT id, title, created_at, updated_at FROM chat_sessions WHERE user_id = ? ORDER BY updated_at DESC LIMIT 50",
            (user["username"],),
        ).fetchall()
        return ChatHistoryList(
            sessions=[
                ChatHistorySession(id=r[0], title=r[1], created_at=r[2], updated_at=r[3])
                for r in rows
            ]
        )


@router.post("/sessions", response_model=ChatHistorySession)
def create_session(user: dict = Depends(current_user_if_required)):
    import uuid
    with get_conn() as conn:
        _ensure_table(conn)
        session_id = uuid.uuid4().hex[:12]
        now = datetime.now(timezone.utc).isoformat()
        conn.execute(
            "INSERT INTO chat_sessions (id, user_id, title, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
            (session_id, user["username"], "Новый чат", now, now),
        )
        conn.commit()
        return ChatHistorySession(id=session_id, title="Новый чат", created_at=now, updated_at=now)


@router.get("/sessions/{session_id}/messages")
def list_messages(session_id: str, user: dict = Depends(current_user_if_required)):
    import json
    with get_conn() as conn:
        _ensure_table(conn)
        # Verify ownership
        row = conn.execute(
            "SELECT id FROM chat_sessions WHERE id = ? AND user_id = ?",
            (session_id, user["username"]),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Session not found")

        rows = conn.execute(
            "SELECT role, content, sql, data, navigation, created_at FROM chat_messages WHERE session_id = ? ORDER BY id",
            (session_id,),
        ).fetchall()

        return [
            {
                "role": r[0],
                "content": r[1],
                "sql": r[2],
                "data": json.loads(r[3]) if r[3] else None,
                "navigation": json.loads(r[4]) if r[4] else None,
                "created_at": r[5],
            }
            for r in rows
        ]


@router.post("/sessions/{session_id}/messages")
def add_message(session_id: str, message: ChatHistoryMessage, user: dict = Depends(current_user_if_required)):
    import json
    with get_conn() as conn:
        _ensure_table(conn)

        # Verify ownership
        row = conn.execute(
            "SELECT id FROM chat_sessions WHERE id = ? AND user_id = ?",
            (session_id, user["username"]),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Session not found")

        now = datetime.now(timezone.utc).isoformat()
        conn.execute(
            "INSERT INTO chat_messages (session_id, role, content, sql, data, navigation, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (session_id, message.role, message.content, message.sql,
             json.dumps(message.data) if message.data else None,
             json.dumps(message.navigation) if message.navigation else None,
             now),
        )
        # Update session timestamp and title from first user message
        conn.execute("UPDATE chat_sessions SET updated_at = ? WHERE id = ?", (now, session_id))
        if message.role == "user":
            existing_title = conn.execute("SELECT title FROM chat_sessions WHERE id = ?", (session_id,)).fetchone()
            if existing_title and existing_title[0] == "Новый чат":
                title = message.content[:60] + ("..." if len(message.content) > 60 else "")
                conn.execute("UPDATE chat_sessions SET title = ? WHERE id = ?", (title, session_id))
        conn.commit()
        return {"ok": True}


@router.delete("/sessions/{session_id}")
def delete_session(session_id: str, user: dict = Depends(current_user_if_required)):
    with get_conn() as conn:
        _ensure_table(conn)
        conn.execute(
            "DELETE FROM chat_messages WHERE session_id = ? AND session_id IN (SELECT id FROM chat_sessions WHERE user_id = ?)",
            (session_id, user["username"]),
        )
        conn.execute(
            "DELETE FROM chat_sessions WHERE id = ? AND user_id = ?",
            (session_id, user["username"]),
        )
        conn.commit()
        return {"ok": True}

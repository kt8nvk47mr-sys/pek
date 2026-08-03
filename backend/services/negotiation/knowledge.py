"""Knowledge layer — notes and reference examples."""
from __future__ import annotations

import json

from ..db import get_conn, row_to_dict
from .exceptions import NotFoundError, ValidationError


class KnowledgeBase:
    """Opponent notes CRUD, aggregation, and reference examples."""

    # ── Notes ─────────────────────────────────────────────────────────────────

    def add_note(
        self,
        negotiation_id: int,
        author: str,
        text: str,
        category: str = "insight",
        sentiment: float | None = None,
        importance: int = 3,
        linked_segment_id: int | None = None,
    ) -> int:
        if not text or not text.strip():
            raise ValidationError("Text is required")
        if not author or not author.strip():
            raise ValidationError("Author is required")
        with get_conn() as conn:
            cursor = conn.execute(
                """INSERT INTO opponent_notes
                    (negotiation_id, author, text, category, sentiment, importance, linked_segment_id)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (negotiation_id, author.strip(), text.strip(), category, sentiment, importance, linked_segment_id),
            )
            conn.commit()
            return cursor.lastrowid

    def list_notes(self, negotiation_id: int) -> list[dict]:
        with get_conn() as conn:
            conn.row_factory = None
            cursor = conn.execute(
                "SELECT * FROM opponent_notes WHERE negotiation_id = ? ORDER BY created_at DESC",
                (negotiation_id,),
            )
            rows = cursor.fetchall()
            return [row_to_dict(cursor, row) for row in rows]

    def get_note(self, note_id: int) -> dict:
        with get_conn() as conn:
            conn.row_factory = None
            cursor = conn.execute("SELECT * FROM opponent_notes WHERE id = ?", (note_id,))
            row = cursor.fetchone()
            if not row:
                raise NotFoundError(f"Note {note_id} not found")
            return row_to_dict(cursor, row)

    def delete_note(self, note_id: int) -> None:
        with get_conn() as conn:
            cursor = conn.execute("DELETE FROM opponent_notes WHERE id = ?", (note_id,))
            conn.commit()
            if cursor.rowcount == 0:
                raise NotFoundError(f"Note {note_id} not found")

    def aggregate_notes(self, opponent_id: int) -> str:
        """Mechanical aggregation — concatenate all notes for opponent."""
        with get_conn() as conn:
            conn.row_factory = None
            rows = conn.execute("""
                SELECT n.date, n.topic, on2.author, on2.text, on2.category, on2.importance
                FROM opponent_notes on2
                JOIN negotiations n ON on2.negotiation_id = n.id
                WHERE n.opponent_id = ?
                ORDER BY n.date ASC, on2.importance DESC
            """, (opponent_id,)).fetchall()

        if not rows:
            return ""
        parts = []
        for row in rows:
            date, topic, author, text, category, importance = row
            parts.append(f"[{date}] {topic} | {author} ({category}, ★{importance}): {text}")
        return "\n".join(parts)

    def get_notes_summary(self, opponent_id: int) -> str:
        """On-demand AI summary of all notes for opponent."""
        from ..openai_client import get_client, get_model

        with get_conn() as conn:
            conn.row_factory = None
            opp = conn.execute("SELECT name FROM opponents WHERE id = ?", (opponent_id,)).fetchone()
            if not opp:
                raise NotFoundError(f"Opponent {opponent_id} not found")

        notes_text = self.aggregate_notes(opponent_id)
        if not notes_text:
            return "Нет заметок для анализа."

        from . import prompts as p

        client = get_client()
        response = client.chat.completions.create(
            model=get_model(),
            messages=[{"role": "user", "content": p.notes_summary(opp[0], notes_text)}],
            max_tokens=500,
            temperature=0.7,
        )
        return response.choices[0].message.content.strip()

    # ── Reference Examples ────────────────────────────────────────────────────

    def propose_example(
        self,
        opponent_id: int,
        action: str,
        context: str | None = None,
        outcome: str | None = None,
        tags: list[str] | None = None,
        transcript_segment_id: int | None = None,
    ) -> int:
        """AI proposes a reference example (unconfirmed by default)."""
        with get_conn() as conn:
            cursor = conn.execute(
                """INSERT INTO reference_examples
                    (opponent_id, transcript_segment_id, context, action, outcome, tags, is_confirmed)
                VALUES (?, ?, ?, ?, ?, ?, 0)""",
                (opponent_id, transcript_segment_id, context, action, outcome, json.dumps(tags or [])),
            )
            conn.commit()
            return cursor.lastrowid

    def confirm_example(self, example_id: int, confirmed_by: str) -> None:
        """Human confirms a proposed example."""
        with get_conn() as conn:
            cursor = conn.execute(
                "UPDATE reference_examples SET is_confirmed = 1, confirmed_by = ? WHERE id = ?",
                (confirmed_by, example_id),
            )
            conn.commit()
            if cursor.rowcount == 0:
                raise NotFoundError(f"Example {example_id} not found")

    def list_examples(self, opponent_id: int, confirmed_only: bool = True) -> list[dict]:
        with get_conn() as conn:
            conn.row_factory = None
            if confirmed_only:
                cursor = conn.execute(
                    "SELECT * FROM reference_examples WHERE opponent_id = ? AND is_confirmed = 1 ORDER BY created_at DESC",
                    (opponent_id,),
                )
            else:
                cursor = conn.execute(
                    "SELECT * FROM reference_examples WHERE opponent_id = ? ORDER BY created_at DESC",
                    (opponent_id,),
                )
            rows = cursor.fetchall()
            result = []
            for row in rows:
                d = row_to_dict(cursor, row)
                if d.get("tags") and isinstance(d["tags"], str):
                    d["tags"] = json.loads(d["tags"])
                result.append(d)
            return result

    def delete_example(self, example_id: int) -> None:
        with get_conn() as conn:
            cursor = conn.execute("DELETE FROM reference_examples WHERE id = ?", (example_id,))
            conn.commit()
            if cursor.rowcount == 0:
                raise NotFoundError(f"Example {example_id} not found")

    def get_examples_context(self, opponent_id: int, limit: int = 5) -> str:
        """Format confirmed examples as context for prompts."""
        examples = self.list_examples(opponent_id, confirmed_only=True)
        if not examples:
            return ""
        parts = ["Примеры успешного поведения:"]
        for ex in examples[:limit]:
            line = f"- {ex['action']}"
            if ex.get("outcome"):
                line += f" → {ex['outcome']}"
            if ex.get("tags"):
                line += f" [{', '.join(ex['tags'])}]"
            parts.append(line)
        return "\n".join(parts)

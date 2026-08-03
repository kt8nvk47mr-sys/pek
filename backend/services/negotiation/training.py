"""Training session lifecycle, history, stats, leaderboard."""
from __future__ import annotations

import json
import uuid

from ..db import get_conn, row_to_dict
from .exceptions import NotFoundError
from . import prompts


class TrainingEngine:
    """Training state machine, history, stats, and leaderboard."""

    def start_training(self, opponent_id: int, scenario: str, user_id: int | None = None) -> dict:
        from ..openai_client import get_client, get_model
        profile = self.get_profile(opponent_id)
        if not profile:
            raise NotFoundError("No profile found. Analyze opponent first.")

        client = get_client()
        system_prompt = prompts.virtual_opponent_system(profile)

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Scenario: {scenario}. Let's begin negotiations."},
        ]
        response = client.chat.completions.create(model=get_model(), messages=messages)
        messages.append({"role": "assistant", "content": response.choices[0].message.content})

        session_id = str(uuid.uuid4())
        with get_conn() as conn:
            conn.execute(
                "INSERT INTO simulation_sessions (id, user_id, opponent_id, scenario, messages) VALUES (?, ?, ?, ?, ?)",
                (session_id, user_id, opponent_id, scenario, json.dumps(messages)),
            )
            conn.commit()

        return {"session_id": session_id, "messages": messages, "scenario": scenario}

    def continue_training(self, session_id: str, user_message: str) -> str:
        from ..openai_client import get_client, get_model
        with get_conn() as conn:
            conn.row_factory = None
            cur = conn.execute("SELECT * FROM simulation_sessions WHERE id = ?", (session_id,))
            row = cur.fetchone()
            if not row:
                raise NotFoundError("Session not found. Start a new training session.")
            session = row_to_dict(cur, row)

        messages = json.loads(session["messages"])
        client = get_client()
        messages.append({"role": "user", "content": user_message})
        response = client.chat.completions.create(model=get_model(), messages=messages)
        reply = response.choices[0].message.content
        messages.append({"role": "assistant", "content": reply})

        with get_conn() as conn:
            conn.execute("UPDATE simulation_sessions SET messages = ? WHERE id = ?", (json.dumps(messages), session_id))
            conn.commit()

        return reply

    def continue_training_stream(self, session_id: str, user_message: str):
        """Yield (event_type, data) tuples for SSE streaming."""
        import json as _json
        from ..openai_client import get_client, get_model
        with get_conn() as conn:
            conn.row_factory = None
            cur = conn.execute("SELECT * FROM simulation_sessions WHERE id = ?", (session_id,))
            row = cur.fetchone()
            if not row:
                raise NotFoundError("Session not found. Start a new training session.")
            session = row_to_dict(cur, row)

        messages = _json.loads(session["messages"])
        client = get_client()
        messages.append({"role": "user", "content": user_message})

        stream = client.chat.completions.create(model=get_model(), messages=messages, stream=True)
        full_reply = []
        for chunk in stream:
            delta = chunk.choices[0].delta
            if delta.content:
                full_reply.append(delta.content)
                yield ("token", delta.content)

        reply = "".join(full_reply)
        messages.append({"role": "assistant", "content": reply})

        with get_conn() as conn:
            conn.execute("UPDATE simulation_sessions SET messages = ? WHERE id = ?", (_json.dumps(messages), session_id))
            conn.commit()

        yield ("done", reply)

    def evaluate_training(self, session_id: str, user_id: int | None = None) -> dict:
        from ..openai_client import get_client, get_model
        from ..badges import check_badges

        with get_conn() as conn:
            conn.row_factory = None
            cur = conn.execute("SELECT * FROM simulation_sessions WHERE id = ?", (session_id,))
            row = cur.fetchone()
            if not row:
                raise NotFoundError("Session not found. Start a new training session.")
            session = row_to_dict(cur, row)

        messages = json.loads(session["messages"])
        conversation = "\n".join(f"{m['role']}: {m['content']}" for m in messages if m["role"] != "system")

        examples_context = self.get_examples_context(session["opponent_id"])
        client = get_client()
        prompt = prompts.session_evaluation(conversation, examples_context)

        response = client.chat.completions.create(
            model=get_model(),
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
        )
        result = json.loads(response.choices[0].message.content)

        with get_conn() as conn:
            if user_id and not session.get("user_id"):
                conn.execute(
                    "UPDATE simulation_sessions SET score = ?, feedback = ?, user_id = ? WHERE id = ?",
                    (result.get("overall_score"), json.dumps(result), user_id, session_id),
                )
            else:
                conn.execute(
                    "UPDATE simulation_sessions SET score = ?, feedback = ? WHERE id = ?",
                    (result.get("overall_score"), json.dumps(result), session_id),
                )
            conn.commit()

        new_badges = []
        if user_id:
            new_badges = check_badges(user_id)

        return {**result, "new_badges": new_badges}

    def get_hint(self, session_id: str, opponent_id: int) -> str:
        from ..openai_client import get_client, get_model
        profile = self.get_profile(opponent_id)
        if not profile:
            raise NotFoundError("No profile found. Analyze opponent first.")

        with get_conn() as conn:
            conn.row_factory = None
            row = conn.execute("SELECT messages FROM simulation_sessions WHERE id = ?", (session_id,)).fetchone()
            if not row:
                raise NotFoundError("Session not found.")
            messages = json.loads(row[0])

        recent = [m for m in messages if m["role"] != "system"][-6:]
        conversation = "\n".join(f"{m['role']}: {m['content'][:200]}" for m in recent)

        examples_context = self.get_examples_context(opponent_id)
        prompt = prompts.coach_hint(profile, conversation, examples_context)

        client = get_client()
        response = client.chat.completions.create(
            model=get_model(),
            messages=[{"role": "user", "content": prompt}],
            max_tokens=100,
            temperature=0.7,
        )
        return response.choices[0].message.content.strip()

    def get_session(self, session_id: str) -> dict:
        with get_conn() as conn:
            conn.row_factory = None
            cur = conn.execute(
                """SELECT s.*, o.name as opponent_name
                FROM simulation_sessions s
                JOIN opponents o ON s.opponent_id = o.id
                WHERE s.id = ?""",
                (session_id,),
            )
            row = cur.fetchone()
            if not row:
                raise NotFoundError("Session not found")
            result = row_to_dict(cur, row)
            result["opponent_name"] = row[-1] if len(row) > len(cur.description) else None
            if result.get("messages"):
                result["messages"] = json.loads(result["messages"])
            if result.get("feedback"):
                result["feedback"] = json.loads(result["feedback"])
            return result

    def get_history(self, opponent_id: int | None = None, limit: int = 50, offset: int = 0) -> list[dict]:
        with get_conn() as conn:
            conn.row_factory = None
            if opponent_id:
                cursor = conn.execute(
                    """SELECT id, opponent_id, scenario, score, feedback, created_at
                    FROM simulation_sessions
                    WHERE opponent_id = ? AND score IS NOT NULL
                    ORDER BY created_at DESC LIMIT ? OFFSET ?""",
                    (opponent_id, limit, offset),
                )
            else:
                cursor = conn.execute(
                    """SELECT id, opponent_id, scenario, score, feedback, created_at
                    FROM simulation_sessions
                    WHERE score IS NOT NULL
                    ORDER BY created_at DESC LIMIT ? OFFSET ?""",
                    (limit, offset),
                )
            rows = cursor.fetchall()
            return [row_to_dict(cursor, row) for row in rows]

    def get_stats(self, opponent_id: int | None = None) -> dict | None:
        with get_conn() as conn:
            conn.row_factory = None
            if opponent_id:
                row = conn.execute(
                    """SELECT COUNT(*) as total_sessions, AVG(score) as avg_score,
                    MAX(score) as best_score, MIN(created_at) as first_session,
                    MAX(created_at) as last_session
                    FROM simulation_sessions WHERE opponent_id = ? AND score IS NOT NULL""",
                    (opponent_id,),
                ).fetchone()
            else:
                row = conn.execute(
                    """SELECT COUNT(*) as total_sessions, AVG(score) as avg_score,
                    MAX(score) as best_score, MIN(created_at) as first_session,
                    MAX(created_at) as last_session
                    FROM simulation_sessions WHERE score IS NOT NULL"""
                ).fetchone()
            if not row or row[0] == 0:
                return None
            return {
                "total_sessions": row[0],
                "avg_score": round(row[1], 1) if row[1] else 0,
                "best_score": row[2],
                "first_session": row[3],
                "last_session": row[4],
            }

    def get_leaderboard(self) -> list[dict]:
        with get_conn() as conn:
            conn.row_factory = None
            rows = conn.execute(
                """SELECT o.id as opponent_id, o.name as opponent_name, o.company,
                COUNT(s.id) as sessions, ROUND(AVG(s.score), 1) as avg_score, MAX(s.score) as best_score
                FROM simulation_sessions s
                JOIN opponents o ON s.opponent_id = o.id
                WHERE s.score IS NOT NULL
                GROUP BY o.id ORDER BY avg_score DESC"""
            ).fetchall()
            return [dict(zip(["opponent_id", "opponent_name", "company", "sessions", "avg_score", "best_score"], row)) for row in rows]

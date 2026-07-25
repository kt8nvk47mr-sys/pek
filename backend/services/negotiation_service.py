"""NegotiationService — CRUD for opponents and negotiations, audio, analytics, training, TTS."""
from __future__ import annotations

import json
import os
import shutil
from pathlib import Path
from typing import Any

from .db import DB_PATH, get_conn


class NotFoundError(Exception):
    pass


class ValidationError(Exception):
    pass


class OpponentsMixin:
    """Opponent CRUD operations."""

    def list_opponents(self) -> list[dict]:
        with get_conn() as conn:
            conn.row_factory = None
            rows = conn.execute("""
                SELECT o.*, s.name as supplier_name,
                       p.negotiation_style
                FROM opponents o
                LEFT JOIN suppliers s ON o.supplier_id = s.supplier_id
                LEFT JOIN (
                    SELECT opponent_id, negotiation_style,
                           ROW_NUMBER() OVER (PARTITION BY opponent_id ORDER BY created_at DESC) as rn
                    FROM opponent_profiles
                ) p ON o.id = p.opponent_id AND p.rn = 1
                ORDER BY o.name
            """).fetchall()
            return [self._row_to_dict(conn, row) for row in rows]

    def get_opponent(self, opponent_id: int) -> dict:
        with get_conn() as conn:
            conn.row_factory = None
            row = conn.execute("SELECT * FROM opponents WHERE id = ?", (opponent_id,)).fetchone()
            if not row:
                raise NotFoundError(f"Opponent {opponent_id} not found")
            return self._row_to_dict(conn, row)

    def create_opponent(
        self,
        name: str,
        role: str,
        company: str,
        supplier_id: int | None = None,
        contact_info: str | None = None,
        notes: str | None = None,
    ) -> int:
        if not name or not name.strip():
            raise ValidationError("Name is required")
        with get_conn() as conn:
            cursor = conn.execute(
                """INSERT INTO opponents (supplier_id, name, role, company, contact_info, notes)
                VALUES (?, ?, ?, ?, ?, ?)""",
                (supplier_id, name.strip(), role.strip(), company.strip(), contact_info, notes),
            )
            conn.commit()
            return cursor.lastrowid

    def update_opponent(self, opponent_id: int, **fields: Any) -> None:
        allowed = {"name", "role", "company", "supplier_id", "contact_info", "notes"}
        updates = {k: v for k, v in fields.items() if k in allowed and v is not None}
        if not updates:
            raise ValidationError("No fields to update")
        set_clause = ", ".join(f"{k} = ?" for k in updates)
        values = list(updates.values()) + [opponent_id]
        with get_conn() as conn:
            cursor = conn.execute(f"UPDATE opponents SET {set_clause} WHERE id = ?", values)
            conn.commit()
            if cursor.rowcount == 0:
                raise NotFoundError(f"Opponent {opponent_id} not found")

    def delete_opponent(self, opponent_id: int) -> None:
        with get_conn() as conn:
            cursor = conn.execute("DELETE FROM opponents WHERE id = ?", (opponent_id,))
            conn.commit()
            if cursor.rowcount == 0:
                raise NotFoundError(f"Opponent {opponent_id} not found")

    @staticmethod
    def _row_to_dict(conn, row) -> dict:
        if conn.row_factory is None:
            # Raw tuple — fetch column names
            cols = [desc[0] for desc in conn.execute("SELECT * FROM opponents LIMIT 0").description]
            return dict(zip(cols, row))
        return dict(row)


class NegotiationsMixin:
    """Negotiation CRUD operations."""

    def list_negotiations(self, opponent_id: int | None = None) -> list[dict]:
        with get_conn() as conn:
            conn.row_factory = None
            if opponent_id:
                rows = conn.execute(
                    """SELECT n.*, o.name as opponent_name
                    FROM negotiations n JOIN opponents o ON n.opponent_id = o.id
                    WHERE n.opponent_id = ? ORDER BY n.date DESC""",
                    (opponent_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    """SELECT n.*, o.name as opponent_name
                    FROM negotiations n JOIN opponents o ON n.opponent_id = o.id
                    ORDER BY n.date DESC"""
                ).fetchall()
            return [self._row_to_dict_neg(conn, row) for row in rows]

    def create_negotiation(
        self,
        opponent_id: int,
        date: str,
        topic: str,
        our_goals: str | None = None,
        outcome: str | None = None,
        notes: str | None = None,
    ) -> int:
        if not date or not topic:
            raise ValidationError("date and topic are required")
        with get_conn() as conn:
            cursor = conn.execute(
                """INSERT INTO negotiations (opponent_id, date, topic, our_goals, outcome, notes)
                VALUES (?, ?, ?, ?, ?, ?)""",
                (opponent_id, date, topic, our_goals, outcome, notes),
            )
            conn.commit()
            return cursor.lastrowid

    def get_deal_history(self, opponent_id: int) -> list[dict]:
        with get_conn() as conn:
            conn.row_factory = None
            rows = conn.execute(
                """SELECT p.date, p.material, p.volume_tons, p.price_per_ton, p.total_cost,
                c.contract_number, c.start_date as contract_start, c.end_date as contract_end
                FROM purchases p
                LEFT JOIN contracts c ON p.supplier_id = c.supplier_id
                WHERE p.supplier_id = (SELECT supplier_id FROM opponents WHERE id = ?)
                ORDER BY p.date DESC LIMIT 50""",
                (opponent_id,),
            ).fetchall()
            cols = ["date", "material", "volume_tons", "price_per_ton",
                    "total_cost", "contract_number", "contract_start", "contract_end"]
            return [dict(zip(cols, row)) for row in rows]

    @staticmethod
    def _row_to_dict_neg(conn, row) -> dict:
        cols = [desc[0] for desc in conn.execute("SELECT * FROM negotiations LIMIT 0").description]
        return dict(zip(cols, row))


class AudioMixin:
    """Audio upload, transcription, and listing operations."""

    def upload_audio(self, negotiation_id: int, filename: str, file_bytes: bytes) -> int:
        upload_dir = str(DB_PATH.parent / "uploads" / "audio")
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, f"neg_{negotiation_id}_{filename}")
        with open(file_path, "wb") as f:
            f.write(file_bytes)
        ext = filename.rsplit(".", 1)[-1] if "." in filename else ""
        with get_conn() as conn:
            cursor = conn.execute(
                """INSERT INTO audio_recordings (negotiation_id, file_path, format, transcription_status)
                VALUES (?, ?, ?, 'pending')""",
                (negotiation_id, file_path, ext),
            )
            conn.commit()
            return cursor.lastrowid

    def transcribe(self, recording_id: int) -> dict:
        from ..integrations.whisper_service import transcribe_audio

        with get_conn() as conn:
            conn.row_factory = None
            row = conn.execute("SELECT file_path FROM audio_recordings WHERE id = ?", (recording_id,)).fetchone()
            if not row:
                raise NotFoundError(f"Recording {recording_id} not found")
            file_path = row[0]
            if not os.path.exists(file_path):
                raise ValidationError("Audio file not found on disk")

            try:
                result = transcribe_audio(file_path)
            except Exception as e:
                conn.execute("UPDATE audio_recordings SET transcription_status = 'failed' WHERE id = ?", (recording_id,))
                conn.commit()
                raise ValidationError(f"Transcription failed: {e}")

            cursor = conn.execute(
                """INSERT INTO transcripts (recording_id, text, language, word_count)
                VALUES (?, ?, ?, ?)""",
                (recording_id, result["text"], result["language"], len(result["text"].split())),
            )
            transcript_id = cursor.lastrowid
            for seg in result["segments"]:
                conn.execute(
                    """INSERT INTO transcript_segments (transcript_id, text, start_time, end_time)
                    VALUES (?, ?, ?, ?)""",
                    (transcript_id, seg["text"], seg["start"], seg["end"]),
                )
            conn.execute("UPDATE audio_recordings SET transcription_status = 'completed' WHERE id = ?", (recording_id,))
            conn.commit()
            return {
                "transcript_id": transcript_id,
                "word_count": len(result["text"].split()),
                "segments_count": len(result["segments"]),
            }

    def list_recordings(self, negotiation_id: int) -> list[dict]:
        with get_conn() as conn:
            conn.row_factory = None
            rows = conn.execute(
                "SELECT * FROM audio_recordings WHERE negotiation_id = ? ORDER BY id DESC",
                (negotiation_id,),
            ).fetchall()
            return [self._row_to_dict_table(conn, row, "audio_recordings") for row in rows]

    def list_transcripts(self, negotiation_id: int) -> list[dict]:
        with get_conn() as conn:
            conn.row_factory = None
            rows = conn.execute(
                """SELECT t.*, a.format, a.duration_sec
                FROM transcripts t
                JOIN audio_recordings a ON t.recording_id = a.id
                WHERE a.negotiation_id = ?
                ORDER BY t.created_at DESC""",
                (negotiation_id,),
            ).fetchall()
            return [self._row_to_dict_table(conn, row, "transcripts") for row in rows]

    def list_segments(self, transcript_id: int) -> list[dict]:
        with get_conn() as conn:
            conn.row_factory = None
            rows = conn.execute(
                "SELECT * FROM transcript_segments WHERE transcript_id = ? ORDER BY start_time ASC",
                (transcript_id,),
            ).fetchall()
            return [self._row_to_dict_table(conn, row, "transcript_segments") for row in rows]

    @staticmethod
    def _row_to_dict_table(conn, row, table: str) -> dict:
        cols = [desc[0] for desc in conn.execute(f"SELECT * FROM {table} LIMIT 0").description]
        return dict(zip(cols, row))


class AnalyticsMixin:
    """NLP analysis, opponent profiles, strategy, and recommendations."""

    def analyze_opponent(self, opponent_id: int) -> dict:
        from .openai_client import get_client, get_model

        with get_conn() as conn:
            conn.row_factory = None
            rows = conn.execute("""
                SELECT t.text FROM transcripts t
                JOIN audio_recordings a ON t.recording_id = a.id
                JOIN negotiations n ON a.negotiation_id = n.id
                WHERE n.opponent_id = ?
            """, (opponent_id,)).fetchall()
            if not rows:
                raise NotFoundError("No transcripts found for this opponent")

            combined_text = "\n".join(r[0] for r in rows)

        client = get_client()
        prompt = f"""Analyze this negotiation transcript and extract the opponent's behavioral profile.

Transcript:
{combined_text[:8000]}

Return JSON with fields:
- negotiation_style: aggressive/passive/collaborative/mixed
- pressure_tactics: list of pressure tactics used
- weaknesses: list of weaknesses identified
- strengths: list of strengths identified
- communication_patterns: description of communication style
- risk_tolerance: low/medium/high
- trigger_topics: topics that cause emotional reactions
- concession_patterns: when and under what conditions they concede

Return ONLY valid JSON, no markdown."""

        response = client.chat.completions.create(
            model=get_model(),
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
        )
        profile = json.loads(response.choices[0].message.content)

        with get_conn() as conn:
            conn.execute("""
                INSERT INTO opponent_profiles
                    (opponent_id, negotiation_style, pressure_tactics, weaknesses, strengths,
                     communication_patterns, risk_tolerance)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                opponent_id,
                profile.get("negotiation_style"),
                json.dumps(profile.get("pressure_tactics", [])),
                json.dumps(profile.get("weaknesses", [])),
                json.dumps(profile.get("strengths", [])),
                profile.get("communication_patterns"),
                profile.get("risk_tolerance"),
            ))
            conn.execute("""
                DELETE FROM opponent_profiles
                WHERE opponent_id = ? AND id != last_insert_rowid()
            """, (opponent_id,))
            conn.commit()

        return profile

    def get_profile(self, opponent_id: int) -> dict | None:
        with get_conn() as conn:
            conn.row_factory = None
            row = conn.execute(
                "SELECT * FROM opponent_profiles WHERE opponent_id = ? ORDER BY created_at DESC LIMIT 1",
                (opponent_id,),
            ).fetchone()
            if not row:
                return None
            cols = [desc[0] for desc in conn.execute("SELECT * FROM opponent_profiles LIMIT 0").description]
            record = dict(zip(cols, row))
            for field in ("pressure_tactics", "weaknesses", "strengths"):
                if record.get(field) and isinstance(record[field], str):
                    record[field] = json.loads(record[field])
            return record

    def get_strategy(self, opponent_id: int, our_goals: str | None = None) -> dict:
        from .openai_client import get_client, get_model

        with get_conn() as conn:
            conn.row_factory = None
            opp = conn.execute("SELECT name FROM opponents WHERE id = ?", (opponent_id,)).fetchone()
            if not opp:
                raise NotFoundError(f"Opponent {opponent_id} not found")
            row = conn.execute(
                "SELECT * FROM opponent_profiles WHERE opponent_id = ? ORDER BY created_at DESC LIMIT 1",
                (opponent_id,),
            ).fetchone()
            if not row:
                raise NotFoundError("No profile found. Analyze opponent first.")

            cols = [desc[0] for desc in conn.execute("SELECT * FROM opponent_profiles LIMIT 0").description]
            profile_row = dict(zip(cols, row))

        profile = {
            "negotiation_style": profile_row.get("negotiation_style"),
            "pressure_tactics": json.loads(profile_row["pressure_tactics"]) if profile_row.get("pressure_tactics") else [],
            "weaknesses": json.loads(profile_row["weaknesses"]) if profile_row.get("weaknesses") else [],
            "strengths": json.loads(profile_row["strengths"]) if profile_row.get("strengths") else [],
            "communication_patterns": profile_row.get("communication_patterns"),
            "risk_tolerance": profile_row.get("risk_tolerance"),
        }

        client = get_client()
        prompt = f"""Generate a negotiation strategy for meeting with {opp[0]}.

Opponent profile:
- Style: {profile.get('negotiation_style', 'unknown')}
- Tactics: {', '.join(profile.get('pressure_tactics', []))}
- Weaknesses: {', '.join(profile.get('weaknesses', []))}
- Strengths: {', '.join(profile.get('strengths', []))}
- Communication: {profile.get('communication_patterns', 'unknown')}
- Risk tolerance: {profile.get('risk_tolerance', 'unknown')}

Our goals: {our_goals or 'Not specified'}

Generate:
- recommended_approach: overall strategy
- dos_and_donts: specific do's and don'ts
- opening_lines: suggested opening statements
- concessions_strategy: when and how to concede
- key_arguments: strongest arguments to use
- topics_to_avoid: trigger topics to avoid

Return ONLY valid JSON."""

        response = client.chat.completions.create(
            model=get_model(),
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
        )
        strategy = json.loads(response.choices[0].message.content)

        with get_conn() as conn:
            conn.execute(
                """INSERT INTO negotiation_strategies
                    (opponent_id, scenario, recommended_approach, dos_and_donts, opening_lines, concessions_strategy)
                VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    opponent_id,
                    our_goals or "general",
                    strategy.get("recommended_approach"),
                    json.dumps(strategy.get("dos_and_donts", {})),
                    strategy.get("opening_lines"),
                    strategy.get("concessions_strategy"),
                ),
            )
            conn.commit()

        return strategy

    def get_recommendations(self, opponent_id: int) -> str:
        from .openai_client import get_client, get_model

        with get_conn() as conn:
            conn.row_factory = None
            opp = conn.execute("SELECT * FROM opponents WHERE id = ?", (opponent_id,)).fetchone()
            if not opp:
                raise NotFoundError(f"Opponent {opponent_id} not found")

            cols_opp = [desc[0] for desc in conn.execute("SELECT * FROM opponents LIMIT 0").description]
            opp_dict = dict(zip(cols_opp, opp))

            profile = conn.execute(
                "SELECT * FROM opponent_profiles WHERE opponent_id = ? ORDER BY created_at DESC LIMIT 1",
                (opponent_id,),
            ).fetchone()

            deals = conn.execute(
                """SELECT topic, outcome, notes FROM negotiations
                WHERE opponent_id = ? ORDER BY date DESC LIMIT 5""",
                (opponent_id,),
            ).fetchall()

        context = f"Оппонент: {opp_dict['name']}, {opp_dict['role']}, {opp_dict['company']}\n"
        if profile:
            cols_p = [desc[0] for desc in conn.execute("SELECT * FROM opponent_profiles LIMIT 0").description]
            p = dict(zip(cols_p, profile))
            context += f"Стиль: {p.get('negotiation_style')}\n"
            context += f"Тактики: {p.get('pressure_tactics')}\n"
            context += f"Слабости: {p.get('weaknesses')}\n"
            context += f"Сильные стороны: {p.get('strengths')}\n"
        if deals:
            context += "\nПоследние встречи:\n"
            for d in deals:
                context += f"- {d[0]}: {d[1]}\n"

        prompt = f"""Ты — опытный тренер по переговорам. Дай 3-5 конкретных рекомендаций по работе с этим оппонентом.

{context}

Рекомендации должны быть:
1. Конкретными (не общими фразами)
2. Основанными на профиле и истории
3. Практичными (что делать на следующей встрече)

Формат: нумерованный список с кратким обоснованием."""

        client = get_client()
        response = client.chat.completions.create(
            model=get_model(),
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500,
            temperature=0.7,
        )
        return response.choices[0].message.content.strip()

    def compare_opponents(self, opponent_ids: list[int]) -> list[dict]:
        if len(opponent_ids) < 2:
            raise ValidationError("Need at least 2 opponent IDs to compare")

        comparison = []
        with get_conn() as conn:
            conn.row_factory = None
            for opp_id in opponent_ids:
                opp = conn.execute("SELECT * FROM opponents WHERE id = ?", (opp_id,)).fetchone()
                if not opp:
                    continue
                cols_opp = [desc[0] for desc in conn.execute("SELECT * FROM opponents LIMIT 0").description]
                opp_dict = dict(zip(cols_opp, opp))

                profile = conn.execute(
                    "SELECT * FROM opponent_profiles WHERE opponent_id = ? ORDER BY created_at DESC LIMIT 1",
                    (opp_id,),
                ).fetchone()

                stats = conn.execute(
                    """SELECT COUNT(*) as sessions, AVG(score) as avg_score
                    FROM simulation_sessions WHERE opponent_id = ? AND score IS NOT NULL""",
                    (opp_id,),
                ).fetchone()

                profile_data = {}
                if profile:
                    cols_p = [desc[0] for desc in conn.execute("SELECT * FROM opponent_profiles LIMIT 0").description]
                    p = dict(zip(cols_p, profile))
                    profile_data = {
                        "style": p.get("negotiation_style"),
                        "tactics": json.loads(p["pressure_tactics"]) if p.get("pressure_tactics") else [],
                        "weaknesses": json.loads(p["weaknesses"]) if p.get("weaknesses") else [],
                        "strengths": json.loads(p["strengths"]) if p.get("strengths") else [],
                        "risk_tolerance": p.get("risk_tolerance"),
                    }

                comparison.append({
                    "opponent_id": opp_id,
                    "name": opp_dict["name"],
                    "company": opp_dict["company"],
                    **profile_data,
                    "sessions": stats[0] if stats else 0,
                    "avg_score": round(stats[1], 1) if stats and stats[1] else 0,
                })

        return comparison


class TrainingMixin:
    """Training state machine, history, stats, leaderboard, and TTS."""

    def start_training(self, opponent_id: int, scenario: str) -> dict:
        import uuid
        from .openai_client import get_client, get_model

        profile = self.get_profile(opponent_id)
        if not profile:
            raise NotFoundError("No profile found. Analyze opponent first.")

        client = get_client()
        system_prompt = f"""You are a virtual negotiation opponent for training.

Your style: {profile.get('negotiation_style', 'mixed')}
Pressure tactics: {', '.join(profile.get('pressure_tactics', []))}
Weaknesses: {', '.join(profile.get('weaknesses', []))}
Strengths: {', '.join(profile.get('strengths', []))}
Trigger topics: {', '.join(profile.get('trigger_topics', [])) if profile.get('trigger_topics') else 'none'}
Concession patterns: {profile.get('concession_patterns', 'unknown')}

Behave like a real negotiation opponent. React to arguments,
use your tactics, concede only when convincingly pressed on
your weaknesses. Be brief, direct, in Russian."""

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
                (session_id, None, opponent_id, scenario, json.dumps(messages)),
            )
            conn.commit()

        return {"session_id": session_id, "messages": messages, "scenario": scenario}

    def continue_training(self, session_id: str, user_message: str) -> str:
        from .openai_client import get_client, get_model

        with get_conn() as conn:
            conn.row_factory = None
            row = conn.execute("SELECT * FROM simulation_sessions WHERE id = ?", (session_id,)).fetchone()
            if not row:
                raise NotFoundError("Session not found. Start a new training session.")
            cols = [desc[0] for desc in conn.execute("SELECT * FROM simulation_sessions LIMIT 0").description]
            session = dict(zip(cols, row))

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

    def evaluate_training(self, session_id: str) -> dict:
        from .openai_client import get_client, get_model

        with get_conn() as conn:
            conn.row_factory = None
            row = conn.execute("SELECT * FROM simulation_sessions WHERE id = ?", (session_id,)).fetchone()
            if not row:
                raise NotFoundError("Session not found. Start a new training session.")
            cols = [desc[0] for desc in conn.execute("SELECT * FROM simulation_sessions LIMIT 0").description]
            session = dict(zip(cols, row))

        messages = json.loads(session["messages"])
        conversation = "\n".join(f"{m['role']}: {m['content']}" for m in messages if m["role"] != "system")

        client = get_client()
        prompt = f"""Evaluate this negotiation training session.

Dialogue:
{conversation[:6000]}

Rate 1-10:
- tactic_score: tactic usage
- argument_score: argument strength
- goal_achievement: goal attainment
- overall_score: overall performance
- strengths: what was good
- improvements: what to improve
- recommendations: recommendations before real meeting

Return ONLY valid JSON."""

        response = client.chat.completions.create(
            model=get_model(),
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
        )
        result = json.loads(response.choices[0].message.content)

        with get_conn() as conn:
            conn.execute(
                "UPDATE simulation_sessions SET score = ?, feedback = ? WHERE id = ?",
                (result.get("overall_score"), json.dumps(result), session_id),
            )
            conn.commit()

        return result

    def get_hint(self, session_id: str, opponent_id: int) -> str:
        from .openai_client import get_client, get_model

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

        prompt = f"""Ты — тренер по переговорам. Дай ОДНУ краткую подсказку (1-2 предложения) закупщику.

Профиль оппонента: стиль={profile.get('negotiation_style')}, тактики={profile.get('pressure_tactics')}, слабости={profile.get('weaknesses')}

Последние реплики:
{conversation}

Подсказка должна быть конкретной: что делать сейчас, чего избегать, какую тактику применить.
Верни ТОЛЬКО текст подсказки, без JSON и форматирования."""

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
            row = conn.execute(
                """SELECT s.*, o.name as opponent_name
                FROM simulation_sessions s
                JOIN opponents o ON s.opponent_id = o.id
                WHERE s.id = ?""",
                (session_id,),
            ).fetchone()
            if not row:
                raise NotFoundError("Session not found")
            cols = [desc[0] for desc in conn.execute("SELECT * FROM simulation_sessions LIMIT 0").description]
            result = dict(zip(cols, row))
            result["opponent_name"] = row[-1] if len(row) > len(cols) else None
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
            cols = [desc[0] for desc in cursor.description]
            return [dict(zip(cols, row)) for row in rows]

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


class TtsMixin:
    """TTS synthesis and voice listing."""

    def synthesize(self, text: str, voice: str = "male") -> str:
        from ..integrations.tts_service import text_to_speech
        return text_to_speech(text, voice)

    def list_voices(self) -> list[dict]:
        from ..integrations.tts_service import get_available_voices
        return get_available_voices()

    @staticmethod
    def serve_audio(path: str):
        from fastapi.responses import FileResponse
        if not os.path.isfile(path):
            raise NotFoundError("Audio not found")
        return FileResponse(path, media_type="audio/mpeg")


class NegotiationService(OpponentsMixin, NegotiationsMixin, AudioMixin, AnalyticsMixin, TrainingMixin, TtsMixin):
    """Unified service for opponent and negotiation operations."""
    pass

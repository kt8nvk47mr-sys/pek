"""NLP analysis, opponent profiles, strategy generation, recommendations."""
from __future__ import annotations

import json

from ..db import get_conn, row_to_dict
from .exceptions import NotFoundError
from . import prompts


class OpponentAnalytics:
    """NLP analysis, profiles, strategy, and recommendations."""

    def analyze_opponent(self, opponent_id: int) -> dict:
        from ..openai_client import get_client, get_model
        with get_conn() as conn:
            conn.row_factory = None
            rows = conn.execute("""
                SELECT t.text FROM transcripts t
                JOIN audio_recordings a ON t.recording_id = a.id
                JOIN negotiations n ON a.negotiation_id = n.id
                WHERE n.opponent_id = ?
                ORDER BY n.date ASC
            """, (opponent_id,)).fetchall()
            if not rows:
                raise NotFoundError("No transcripts found for this opponent")

            combined_text = "\n".join(r[0] for r in rows)

            neg_rows = conn.execute("""
                SELECT date, topic, our_goals, outcome, notes
                FROM negotiations
                WHERE opponent_id = ?
                ORDER BY date ASC
            """, (opponent_id,)).fetchall()

            context_parts = []
            for neg in neg_rows:
                date, topic, goals, outcome, notes = neg
                parts = [f"Встреча {date}: {topic}"]
                if goals:
                    parts.append(f"  Цели: {goals}")
                if outcome:
                    parts.append(f"  Результат: {outcome}")
                if notes:
                    parts.append(f"  Заметки: {notes}")
                context_parts.append("\n".join(parts))
            context = ""
            if context_parts:
                context = "Контекст встреч:\n" + "\n".join(context_parts)

        client = get_client()
        prompt = prompts.opponent_analysis(combined_text, context)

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
                     communication_patterns, risk_tolerance, trigger_topics, concession_patterns)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                opponent_id,
                profile.get("negotiation_style"),
                json.dumps(profile.get("pressure_tactics", [])),
                json.dumps(profile.get("weaknesses", [])),
                json.dumps(profile.get("strengths", [])),
                profile.get("communication_patterns"),
                profile.get("risk_tolerance"),
                json.dumps(profile.get("trigger_topics", [])),
                profile.get("concession_patterns"),
            ))
            conn.commit()

        return profile

    def get_profile(self, opponent_id: int) -> dict | None:
        with get_conn() as conn:
            conn.row_factory = None
            cursor = conn.execute(
                "SELECT * FROM opponent_profiles WHERE opponent_id = ? ORDER BY created_at DESC LIMIT 1",
                (opponent_id,),
            )
            row = cursor.fetchone()
            if not row:
                return None
            record = row_to_dict(cursor, row)
            for field in ("pressure_tactics", "weaknesses", "strengths", "trigger_topics"):
                if record.get(field) and isinstance(record[field], str):
                    record[field] = json.loads(record[field])
            return record

    def get_strategy(self, opponent_id: int, our_goals: str | None = None, force_regenerate: bool = False) -> dict:
        from ..openai_client import get_client, get_model
        with get_conn() as conn:
            conn.row_factory = None
            opp_cur = conn.execute("SELECT name FROM opponents WHERE id = ?", (opponent_id,))
            opp = opp_cur.fetchone()
            if not opp:
                raise NotFoundError(f"Opponent {opponent_id} not found")

            if not force_regenerate:
                cached = conn.execute(
                    """SELECT recommended_approach, dos_and_donts, opening_lines,
                       concessions_strategy, key_arguments, topics_to_avoid
                    FROM negotiation_strategies
                    WHERE opponent_id = ? AND scenario = ?
                    ORDER BY created_at DESC LIMIT 1""",
                    (opponent_id, our_goals or "general"),
                ).fetchone()
                if cached:
                    return {
                        "recommended_approach": cached[0],
                        "dos_and_donts": json.loads(cached[1]) if cached[1] else {},
                        "opening_lines": cached[2],
                        "concessions_strategy": cached[3],
                        "key_arguments": json.loads(cached[4]) if cached[4] else [],
                        "topics_to_avoid": json.loads(cached[5]) if cached[5] else [],
                    }

            prof_cur = conn.execute(
                "SELECT * FROM opponent_profiles WHERE opponent_id = ? ORDER BY created_at DESC LIMIT 1",
                (opponent_id,),
            )
            row = prof_cur.fetchone()
            if not row:
                raise NotFoundError("No profile found. Analyze opponent first.")

            profile_row = row_to_dict(prof_cur, row)

        profile = {
            "negotiation_style": profile_row.get("negotiation_style"),
            "pressure_tactics": json.loads(profile_row["pressure_tactics"]) if profile_row.get("pressure_tactics") else [],
            "weaknesses": json.loads(profile_row["weaknesses"]) if profile_row.get("weaknesses") else [],
            "strengths": json.loads(profile_row["strengths"]) if profile_row.get("strengths") else [],
            "communication_patterns": profile_row.get("communication_patterns"),
            "risk_tolerance": profile_row.get("risk_tolerance"),
        }

        client = get_client()
        prompt = prompts.negotiation_strategy(opp[0], profile, our_goals)

        response = client.chat.completions.create(
            model=get_model(),
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
        )
        strategy = json.loads(response.choices[0].message.content)

        with get_conn() as conn:
            conn.execute(
                """INSERT INTO negotiation_strategies
                    (opponent_id, scenario, recommended_approach, dos_and_donts,
                     opening_lines, concessions_strategy, key_arguments, topics_to_avoid)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    opponent_id,
                    our_goals or "general",
                    strategy.get("recommended_approach"),
                    json.dumps(strategy.get("dos_and_donts", {})),
                    strategy.get("opening_lines"),
                    strategy.get("concessions_strategy"),
                    json.dumps(strategy.get("key_arguments", [])),
                    json.dumps(strategy.get("topics_to_avoid", [])),
                ),
            )
            conn.commit()

        return strategy

    def get_recommendations(self, opponent_id: int) -> str:
        from ..openai_client import get_client, get_model
        with get_conn() as conn:
            conn.row_factory = None
            opp_cur = conn.execute("SELECT * FROM opponents WHERE id = ?", (opponent_id,))
            opp = opp_cur.fetchone()
            if not opp:
                raise NotFoundError(f"Opponent {opponent_id} not found")
            opp_dict = row_to_dict(opp_cur, opp)

            prof_cur = conn.execute(
                "SELECT * FROM opponent_profiles WHERE opponent_id = ? ORDER BY created_at DESC LIMIT 1",
                (opponent_id,),
            )
            profile = prof_cur.fetchone()

            deals = conn.execute(
                """SELECT topic, outcome, notes FROM negotiations
                WHERE opponent_id = ? ORDER BY date DESC LIMIT 5""",
                (opponent_id,),
            ).fetchall()

        context = f"Оппонент: {opp_dict['name']}, {opp_dict['role']}, {opp_dict['company']}\n"
        if profile:
            p = row_to_dict(prof_cur, profile)
            context += f"Стиль: {p.get('negotiation_style')}\n"
            context += f"Тактики: {p.get('pressure_tactics')}\n"
            context += f"Слабости: {p.get('weaknesses')}\n"
            context += f"Сильные стороны: {p.get('strengths')}\n"
        if deals:
            context += "\nПоследние встречи:\n"
            for d in deals:
                context += f"- {d[0]}: {d[1]}\n"

        prompt = prompts.coach_recommendations(context)

        client = get_client()
        response = client.chat.completions.create(
            model=get_model(),
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500,
            temperature=0.7,
        )
        return response.choices[0].message.content.strip()

"""Opponent and negotiation CRUD, comparison."""
from __future__ import annotations

import json
from typing import Any

from ..db import get_conn, row_to_dict
from .exceptions import NotFoundError, ValidationError


class OpponentCatalog:
    """Opponent CRUD and comparison operations."""

    def list_opponents(self) -> list[dict]:
        with get_conn() as conn:
            conn.row_factory = None
            cursor = conn.execute("""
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
            """)
            rows = cursor.fetchall()
            return [row_to_dict(cursor, row) for row in rows]

    def get_opponent(self, opponent_id: int) -> dict:
        with get_conn() as conn:
            conn.row_factory = None
            cursor = conn.execute("SELECT * FROM opponents WHERE id = ?", (opponent_id,))
            row = cursor.fetchone()
            if not row:
                raise NotFoundError(f"Opponent {opponent_id} not found")
            return row_to_dict(cursor, row)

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

    def compare_opponents(self, opponent_ids: list[int]) -> list[dict]:
        if len(opponent_ids) < 2:
            raise ValidationError("Need at least 2 opponent IDs to compare")

        comparison = []
        with get_conn() as conn:
            conn.row_factory = None
            for opp_id in opponent_ids:
                opp_cur = conn.execute("SELECT * FROM opponents WHERE id = ?", (opp_id,))
                opp = opp_cur.fetchone()
                if not opp:
                    continue
                opp_dict = row_to_dict(opp_cur, opp)

                prof_cur = conn.execute(
                    "SELECT * FROM opponent_profiles WHERE opponent_id = ? ORDER BY created_at DESC LIMIT 1",
                    (opp_id,),
                )
                profile = prof_cur.fetchone()

                stats = conn.execute(
                    """SELECT COUNT(*) as sessions, AVG(score) as avg_score
                    FROM simulation_sessions WHERE opponent_id = ? AND score IS NOT NULL""",
                    (opp_id,),
                ).fetchone()

                profile_data = {}
                if profile:
                    p = row_to_dict(prof_cur, profile)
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


class NegotiationCatalog:
    """Negotiation CRUD and deal history."""

    def list_negotiations(self, opponent_id: int | None = None) -> list[dict]:
        with get_conn() as conn:
            conn.row_factory = None
            if opponent_id:
                cursor = conn.execute(
                    """SELECT n.*, o.name as opponent_name
                    FROM negotiations n JOIN opponents o ON n.opponent_id = o.id
                    WHERE n.opponent_id = ? ORDER BY n.date DESC""",
                    (opponent_id,),
                )
            else:
                cursor = conn.execute(
                    """SELECT n.*, o.name as opponent_name
                    FROM negotiations n JOIN opponents o ON n.opponent_id = o.id
                    ORDER BY n.date DESC"""
                )
            rows = cursor.fetchall()
            return [row_to_dict(cursor, row) for row in rows]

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

"""Badge service — gamification for negotiation training."""
from __future__ import annotations

from .db import get_conn

BADGE_DEFINITIONS = [
    {
        "type": "first_training",
        "name": "Первая тренировка",
        "description": "Завершите первую тренировочную сессию",
    },
    {
        "type": "first_win",
        "name": "Первый успех",
        "description": "Получите оценку ≥ 7/10",
    },
    {
        "type": "score_10",
        "name": "Идеальная оценка",
        "description": "Получите 10/10 за тренировку",
    },
    {
        "type": "avg_8_plus",
        "name": "Стабильный результат",
        "description": "Средний балл ≥ 8 при минимум 5 сессиях",
    },
    {
        "type": "all_opponents",
        "name": "Исследователь",
        "description": "Тренируйтесь со всеми оппонентами",
    },
    {
        "type": "trainings_10",
        "name": "Десятка",
        "description": "Проведите 10 тренировок",
    },
    {
        "type": "trainings_50",
        "name": "Ветеран",
        "description": "Проведите 50 тренировок",
    },
]

_CHECK_QUERIES = {
    "first_training": "SELECT COUNT(*) FROM simulation_sessions WHERE user_id = ? AND score IS NOT NULL",
    "first_win": "SELECT MAX(score) FROM simulation_sessions WHERE user_id = ? AND score IS NOT NULL",
    "score_10": "SELECT MAX(score) FROM simulation_sessions WHERE user_id = ? AND score IS NOT NULL",
    "avg_8_plus": "SELECT AVG(score), COUNT(*) FROM simulation_sessions WHERE user_id = ? AND score IS NOT NULL",
    "all_opponents": "SELECT COUNT(DISTINCT opponent_id) FROM simulation_sessions WHERE user_id = ? AND score IS NOT NULL",
    "trainings_10": "SELECT COUNT(*) FROM simulation_sessions WHERE user_id = ? AND score IS NOT NULL",
    "trainings_50": "SELECT COUNT(*) FROM simulation_sessions WHERE user_id = ? AND score IS NOT NULL",
}


def _condition_met(badge_type: str, row) -> bool:
    """Check if badge condition is met given query result row."""
    if badge_type == "first_training":
        return row[0] >= 1
    if badge_type == "first_win":
        return row[0] is not None and row[0] >= 7
    if badge_type == "score_10":
        return row[0] is not None and row[0] >= 10
    if badge_type == "avg_8_plus":
        avg, count = row[0], row[1]
        return avg is not None and avg >= 8 and count >= 5
    if badge_type == "all_opponents":
        with get_conn() as conn:
            total = conn.execute("SELECT COUNT(*) FROM opponents").fetchone()[0]
        return total > 0 and row[0] >= total
    if badge_type == "trainings_10":
        return row[0] >= 10
    if badge_type == "trainings_50":
        return row[0] >= 50
    return False


def check_badges(user_id: int) -> list[dict]:
    """Check all badge conditions, insert new badges, return newly earned badges."""
    new_badges = []
    with get_conn() as conn:
        conn.row_factory = None
        # Get already unlocked badge types
        existing = conn.execute(
            "SELECT achievement_type FROM achievements WHERE user_id = ?", (user_id,)
        ).fetchall()
        existing_types = {row[0] for row in existing}

        for badge in BADGE_DEFINITIONS:
            if badge["type"] in existing_types:
                continue
            query = _CHECK_QUERIES[badge["type"]]
            row = conn.execute(query, (user_id,)).fetchone()
            if _condition_met(badge["type"], row):
                conn.execute(
                    "INSERT INTO achievements (user_id, achievement_type, achievement_name, description) VALUES (?, ?, ?, ?)",
                    (user_id, badge["type"], badge["name"], badge["description"]),
                )
                new_badges.append({
                    "achievement_type": badge["type"],
                    "name": badge["name"],
                    "description": badge["description"],
                })
        conn.commit()
    return new_badges


def get_user_badges(user_id: int) -> list[dict]:
    """Return all 7 badges with unlock status for given user."""
    with get_conn() as conn:
        conn.row_factory = None
        rows = conn.execute(
            "SELECT achievement_type, unlocked_at FROM achievements WHERE user_id = ?",
            (user_id,),
        ).fetchall()
        unlocked = {row[0]: row[1] for row in rows}

    result = []
    for badge in BADGE_DEFINITIONS:
        is_unlocked = badge["type"] in unlocked
        result.append({
            "achievement_type": badge["type"],
            "name": badge["name"],
            "description": badge["description"],
            "unlocked": is_unlocked,
            "unlocked_at": unlocked.get(badge["type"]),
        })
    return result

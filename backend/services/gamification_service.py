"""Gamification service — achievements, levels, experience for Digital Twin."""
import json
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent.parent / "pitch_bi.db"

# Achievement definitions
ACHIEVEMENTS = {
    "first_session": {"name": "Первая тренировка", "description": "Завершить первую тренировку", "points": 10},
    "sessions_5": {"name": "Новичок", "description": "Пройти 5 тренировок", "points": 25},
    "sessions_10": {"name": "Практикант", "description": "Пройти 10 тренировок", "points": 50},
    "sessions_25": {"name": "Опытный", "description": "Пройти 25 тренировок", "points": 100},
    "sessions_50": {"name": "Мастер", "description": "Пройти 50 тренировок", "points": 200},
    "score_7": {"name": "Хорошая оценка", "description": "Получить оценку 7+", "points": 15},
    "score_9": {"name": "Отличная оценка", "description": "Получить оценку 9+", "points": 30},
    "score_10": {"name": "Перфекционист", "description": "Получить оценку 10", "points": 50},
    "style_aggressive": {"name": "Зубр", "description": "Победить агрессивного оппонента", "points": 20},
    "style_collaborative": {"name": "Дипломат", "description": "Победить коллаборативного оппонента", "points": 20},
    "style_mixed": {"name": "Универсал", "description": "Победить смешанного оппонента", "points": 20},
    "all_styles": {"name": "Мастер стилей", "description": "Победить оппонентов всех стилей", "points": 100},
    "streak_3": {"name": "Серия из 3", "description": "3 тренировки подряд с оценкой 7+", "points": 30},
    "streak_5": {"name": "Серия из 5", "description": "5 тренировок подряд с оценкой 7+", "points": 75},
}

# Level thresholds (experience points)
LEVELS = [
    0, 50, 150, 300, 500, 750, 1050, 1400, 1800, 2250,
    2750, 3300, 3900, 4550, 5250, 6000, 6800, 7650, 8550, 9500,
]


def get_level(experience: int) -> int:
    """Get level from experience points."""
    level = 1
    for i, threshold in enumerate(LEVELS):
        if experience >= threshold:
            level = i + 1
        else:
            break
    return level


def get_experience_for_level(level: int) -> int:
    """Get experience needed for a level."""
    if level <= 1:
        return 0
    if level > len(LEVELS):
        return LEVELS[-1]
    return LEVELS[level - 1]


def check_achievements(user_id: int, session_score: float, opponent_style: str) -> list[dict]:
    """Check and unlock new achievements after a training session."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row

    # Get current stats
    stats = conn.execute(
        "SELECT * FROM user_levels WHERE user_id = ?", (user_id,)
    ).fetchone()

    if not stats:
        # Initialize user
        conn.execute(
            "INSERT INTO user_levels (user_id, level, experience, total_sessions, total_score) VALUES (?, 1, 0, 0, 0)",
            (user_id,),
        )
        stats = {"level": 1, "experience": 0, "total_sessions": 0, "total_score": 0}

    # Update stats
    new_sessions = stats["total_sessions"] + 1
    new_total_score = stats["total_score"] + session_score
    new_experience = stats["experience"] + int(session_score * 10)
    new_level = get_level(new_experience)

    conn.execute(
        "UPDATE user_levels SET level = ?, experience = ?, total_sessions = ?, total_score = ?, updated_at = CURRENT_TIMESTAMP WHERE user_id = ?",
        (new_level, new_experience, new_sessions, new_total_score, user_id),
    )

    # Get unlocked achievements
    unlocked = {
        row["achievement_type"]
        for row in conn.execute(
            "SELECT achievement_type FROM achievements WHERE user_id = ?", (user_id,)
        ).fetchall()
    }

    new_achievements = []

    # Check session-based achievements
    checks = [
        ("first_session", new_sessions >= 1),
        ("sessions_5", new_sessions >= 5),
        ("sessions_10", new_sessions >= 10),
        ("sessions_25", new_sessions >= 25),
        ("sessions_50", new_sessions >= 50),
        ("score_7", session_score >= 7),
        ("score_9", session_score >= 9),
        ("score_10", session_score >= 10),
        ("style_aggressive", opponent_style == "aggressive" and session_score >= 7),
        ("style_collaborative", opponent_style == "collaborative" and session_score >= 7),
        ("style_mixed", opponent_style == "mixed" and session_score >= 7),
    ]

    for achievement_type, condition in checks:
        if condition and achievement_type not in unlocked:
            ach = ACHIEVEMENTS[achievement_type]
            conn.execute(
                "INSERT INTO achievements (user_id, achievement_type, achievement_name, description, points) VALUES (?, ?, ?, ?, ?)",
                (user_id, achievement_type, ach["name"], ach["description"], ach["points"]),
            )
            new_achievements.append({"type": achievement_type, **ach})

    # Check all_styles achievement
    style_achievements = {"style_aggressive", "style_collaborative", "style_mixed"}
    if style_achievements.issubset(set(unlocked) | {a["type"] for a in new_achievements}):
        if "all_styles" not in unlocked:
            ach = ACHIEVEMENTS["all_styles"]
            conn.execute(
                "INSERT INTO achievements (user_id, achievement_type, achievement_name, description, points) VALUES (?, ?, ?, ?, ?)",
                (user_id, "all_styles", ach["name"], ach["description"], ach["points"]),
            )
            new_achievements.append({"type": "all_styles", **ach})

    conn.commit()
    conn.close()

    return new_achievements


def get_user_progress(user_id: int) -> dict:
    """Get user's gamification progress."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row

    stats = conn.execute(
        "SELECT * FROM user_levels WHERE user_id = ?", (user_id,)
    ).fetchone()

    achievements = conn.execute(
        "SELECT * FROM achievements WHERE user_id = ? ORDER BY unlocked_at DESC",
        (user_id,),
    ).fetchall()

    conn.close()

    if not stats:
        return {
            "level": 1,
            "experience": 0,
            "next_level_experience": get_experience_for_level(2),
            "total_sessions": 0,
            "avg_score": 0,
            "achievements": [],
            "total_achievement_points": 0,
        }

    experience = stats["experience"]
    level = stats["level"]
    next_level_exp = get_experience_for_level(level + 1)

    return {
        "level": level,
        "experience": experience,
        "next_level_experience": next_level_exp,
        "progress_to_next": experience - get_experience_for_level(level),
        "total_sessions": stats["total_sessions"],
        "avg_score": round(stats["total_score"] / stats["total_sessions"], 1) if stats["total_sessions"] > 0 else 0,
        "achievements": [dict(a) for a in achievements],
        "total_achievement_points": sum(a["points"] for a in achievements),
    }

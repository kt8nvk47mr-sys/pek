"""Seed script for Digital Twin module — opponents, negotiations, profiles, transcripts."""
import sqlite3
import json
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "pitch_bi.db"

OPPONENTS = [
    {"name": "Виктор Петров", "role": "Директор по продажам", "company": "Уральский КОКС", "supplier_id": 1, "contact_info": "+7 (343) 555-01-01", "notes": "Агрессивный стиль, давление фактами"},
    {"name": "Елена Сидорова", "role": "Коммерческий директор", "company": "Сибирский глинозём", "supplier_id": 2, "contact_info": "+7 (383) 555-02-02", "notes": "Коллаборативный подход, data-driven"},
    {"name": "Дмитрий Козлов", "role": "Руководитель отдела продаж", "company": "МЕТ-Ресурс", "supplier_id": 3, "contact_info": "+7 (495) 555-03-03", "notes": "Смешанный стиль"},
    {"name": "Ольга Морозова", "role": "Менеджер по ключевым клиентам", "company": "Альфа-Энерго", "supplier_id": 4, "contact_info": "+7 (812) 555-04-04", "notes": "Пассивный стиль, избегает конфликтов"},
    {"name": "Александр Волков", "role": "Вице-президент по продажам", "company": "Газпром Нефтехим", "supplier_id": 5, "contact_info": "+7 (861) 555-05-05", "notes": "Агрессивный, монопольная позиция"},
]

NEGOTIATIONS = [
    {"opponent_id": 1, "date": "2025-06-15", "topic": "Пересмотр тарифа на КУП", "our_goals": "Снижение на 8%", "outcome": "Частично достигнута", "notes": "Компромисс -3%"},
    {"opponent_id": 1, "date": "2025-09-20", "topic": "Контракт на Q4 2025", "our_goals": "Фиксация цены", "outcome": "Достигнута", "notes": "Цена зафиксирована"},
    {"opponent_id": 2, "date": "2025-07-10", "topic": "Качество глинозёма", "our_goals": "Повышение Al₂O₃", "outcome": "Достигнута", "notes": "Усиление контроля"},
    {"opponent_id": 2, "date": "2025-11-05", "topic": "Долгосрочный контракт 2026", "our_goals": "Объём 5000 т/мес", "outcome": "В процессе", "notes": None},
    {"opponent_id": 3, "date": "2025-08-12", "topic": "Срыв поставки кокса", "our_goals": "Компенсация", "outcome": "Частично", "notes": "Частичная компенсация"},
    {"opponent_id": 4, "date": "2025-10-18", "topic": "Новый тариф на газ", "our_goals": "Стабилизация цен", "outcome": "Достигнута", "notes": None},
    {"opponent_id": 5, "date": "2025-05-22", "topic": "Цены на нефтепродукты", "our_goals": "Скидка 5%", "outcome": "Не достигнута", "notes": "Без изменений"},
    {"opponent_id": 5, "date": "2025-12-01", "topic": "Контракт 2026 на НК", "our_goals": "Лучшая цена", "outcome": "В процессе", "notes": None},
]

PROFILES = [
    {
        "opponent_id": 1,
        "negotiation_style": "aggressive",
        "pressure_tactics": ["ultimatum", "authority_reference", "scarcity"],
        "weaknesses": ["боится потери крупного клиента", "чувствителен к срокам"],
        "strengths": ["экспертность", "давление фактами"],
        "communication_patterns": "Говорит громко, часто перебивает, ссылается на рыночные данные",
        "risk_tolerance": "high",
    },
    {
        "opponent_id": 2,
        "negotiation_style": "collaborative",
        "pressure_tactics": ["data_driven", "expertise"],
        "weaknesses": ["боится рекламаций", "дорожит репутацией"],
        "strengths": ["гибкость", "долгосрочные отношения"],
        "communication_patterns": "Спокойный тон, приводит данные, ищет компромиссы",
        "risk_tolerance": "low",
    },
    {
        "opponent_id": 5,
        "negotiation_style": "aggressive",
        "pressure_tactics": ["ultimatum", "good_cop_bad_cop", "scarcity"],
        "weaknesses": ["высокий порог конкуренции", "боится потери рынка"],
        "strengths": ["давление", "монопольная позиция"],
        "communication_patterns": "Доминирует в разговоре, ставит ультиматумы",
        "risk_tolerance": "high",
    },
]

STRATEGIES = [
    {
        "opponent_id": 1,
        "scenario": "general",
        "recommended_approach": "Начинать с объёмов, не соглашаться на первый тариф. Ссылаться на конкурентов.",
        "dos_and_donts": {"Делай": ["ссылайся на конкурентов", "требуй обоснование"], "Не делай": ["не соглашайся на ультиматум", "не показывай слабость"]},
        "opening_lines": "Мы ценим партнёрство, но рыночные условия требуют пересмотра",
        "concessions_strategy": "Максимум 3-5% уступки, только за объём",
    },
    {
        "opponent_id": 2,
        "scenario": "general",
        "recommended_approach": "Партнёрский подход, совместное планирование. Предложить стабильные объёмы.",
        "dos_and_donts": {"Делай": ["предложи стабильные объёмы", "обсуди качество"], "Не делай": ["не дави", "не ультиматум"]},
        "opening_lines": "Давайте обсудим взаимовыгодные условия на следующий год",
        "concessions_strategy": "Готовы к компромиссам по качеству в обмен на стабильность",
    },
]

TRANSCRIPTS = [
    {
        "negotiation_id": 1,
        "text": "Петров: Мы вынуждены поднять тариф на 15%. Рыночные цены выросли.\nМы: Наши объёмы стабильны, мы可靠的 партнёр.\nПетров: Рынок диктует условия. Без повышения мы неможем поставлять.\nМы: Давайте найдём компромисс. Мы готовы увеличить объём.\nПетров: Максимум что могу — 12%.\nМы: Мы предлагаем не более 5% с учётом объёмов.\nПетров: Хорошо, 8% и фиксация на год.\nМы: 6% с увеличением объёма на 10%.\nПетров: Согласен.",
        "language": "ru",
        "word_count": 95,
        "segments": [
            {"speaker": "them", "text": "Мы вынуждены поднять тариф на 15%. Рыночные цены выросли.", "start_time": 0, "end_time": 8, "sentiment": -0.6},
            {"speaker": "us", "text": "Наши объёмы стабильны, мы надёжный партнёр.", "start_time": 9, "end_time": 15, "sentiment": 0.2},
            {"speaker": "them", "text": "Рынок диктует условия. Без повышения мы не можем поставлять.", "start_time": 16, "end_time": 24, "sentiment": -0.5},
            {"speaker": "us", "text": "Давайте найдём компромисс. Мы готовы увеличить объём.", "start_time": 25, "end_time": 32, "sentiment": 0.3},
            {"speaker": "them", "text": "Максимум что могу — 12%.", "start_time": 33, "end_time": 37, "sentiment": -0.3},
            {"speaker": "us", "text": "Мы предлагаем не более 5% с учётом объёмов.", "start_time": 38, "end_time": 44, "sentiment": 0.1},
            {"speaker": "them", "text": "Хорошо, 8% и фиксация на год.", "start_time": 45, "end_time": 50, "sentiment": 0.0},
            {"speaker": "us", "text": "6% с увеличением объёма на 10%.", "start_time": 51, "end_time": 56, "sentiment": 0.2},
            {"speaker": "them", "text": "Согласен.", "start_time": 57, "end_time": 59, "sentiment": 0.4},
        ],
    },
    {
        "negotiation_id": 3,
        "text": "Сидорова: Мы провели анализ качества. Al₂O₃ в пределах ТУ.\nМы: Наши данные показывают отклонения в последней партии.\nСидорова: Давайте разберёмся. Я пришлю свежие протоколы.\nМы: Ждём протоколы. Если подтвердится — нужна компенсация.\nСидорова: Мы заинтересованы в качестве. Усилим контроль.\nМы: Хорошо. Ждём результатов.",
        "language": "ru",
        "word_count": 68,
        "segments": [
            {"speaker": "them", "text": "Мы провели анализ качества. Al₂O₃ в пределах ТУ.", "start_time": 0, "end_time": 7, "sentiment": 0.1},
            {"speaker": "us", "text": "Наши данные показывают отклонения в последней партии.", "start_time": 8, "end_time": 14, "sentiment": -0.3},
            {"speaker": "them", "text": "Давайте разберёмся. Я пришлю свежие протоколы.", "start_time": 15, "end_time": 21, "sentiment": 0.2},
            {"speaker": "us", "text": "Ждём протоколы. Если подтвердится — нужна компенсация.", "start_time": 22, "end_time": 29, "sentiment": -0.1},
            {"speaker": "them", "text": "Мы заинтересованы в качестве. Усилим контроль.", "start_time": 30, "end_time": 36, "sentiment": 0.3},
            {"speaker": "us", "text": "Хорошо. Ждём результатов.", "start_time": 37, "end_time": 40, "sentiment": 0.1},
        ],
    },
]


def seed():
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()

    # Check if our specific seed data already exists
    existing = cursor.execute("SELECT name FROM opponents WHERE name = ?", ("Виктор Петров",)).fetchone()
    if existing:
        print(f"Seed data already exists (found: {existing[0]}). Skipping.")
        conn.close()
        return

    # Insert opponents
    for opp in OPPONENTS:
        cursor.execute(
            "INSERT INTO opponents (supplier_id, name, role, company, contact_info, notes) VALUES (?, ?, ?, ?, ?, ?)",
            (opp["supplier_id"], opp["name"], opp["role"], opp["company"], opp["contact_info"], opp["notes"]),
        )
    print(f"Inserted {len(OPPONENTS)} opponents")

    # Insert negotiations
    for neg in NEGOTIATIONS:
        cursor.execute(
            "INSERT INTO negotiations (opponent_id, date, topic, our_goals, outcome, notes) VALUES (?, ?, ?, ?, ?, ?)",
            (neg["opponent_id"], neg["date"], neg["topic"], neg["our_goals"], neg["outcome"], neg["notes"]),
        )
    print(f"Inserted {len(NEGOTIATIONS)} negotiations")

    # Insert profiles
    for profile in PROFILES:
        cursor.execute(
            """INSERT INTO opponent_profiles (opponent_id, negotiation_style, pressure_tactics, weaknesses, strengths, communication_patterns, risk_tolerance)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                profile["opponent_id"],
                profile["negotiation_style"],
                json.dumps(profile["pressure_tactics"]),
                json.dumps(profile["weaknesses"]),
                json.dumps(profile["strengths"]),
                profile["communication_patterns"],
                profile["risk_tolerance"],
            ),
        )
    print(f"Inserted {len(PROFILES)} profiles")

    # Insert strategies
    for strategy in STRATEGIES:
        cursor.execute(
            """INSERT INTO negotiation_strategies (opponent_id, scenario, recommended_approach, dos_and_donts, opening_lines, concessions_strategy)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (
                strategy["opponent_id"],
                strategy["scenario"],
                strategy["recommended_approach"],
                json.dumps(strategy["dos_and_donts"]),
                strategy["opening_lines"],
                strategy["concessions_strategy"],
            ),
        )
    print(f"Inserted {len(STRATEGIES)} strategies")

    # Insert transcripts with segments
    for transcript_data in TRANSCRIPTS:
        cursor.execute(
            "INSERT INTO transcripts (recording_id, text, language, word_count) VALUES (?, ?, ?, ?)",
            (1, transcript_data["text"], transcript_data["language"], transcript_data["word_count"]),
        )
        transcript_id = cursor.lastrowid

        for seg in transcript_data["segments"]:
            cursor.execute(
                "INSERT INTO transcript_segments (transcript_id, speaker, text, start_time, end_time, sentiment) VALUES (?, ?, ?, ?, ?, ?)",
                (transcript_id, seg["speaker"], seg["text"], seg["start_time"], seg["end_time"], seg["sentiment"]),
            )
    print(f"Inserted {len(TRANSCRIPTS)} transcripts with segments")

    conn.commit()
    conn.close()
    print("Seed completed successfully!")


if __name__ == "__main__":
    seed()

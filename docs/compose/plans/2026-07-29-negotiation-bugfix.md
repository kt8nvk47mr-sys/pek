# Negotiation Module Bugfix Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use compose:subagent (recommended) or compose:execute to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Исправить 6 багов в модуле "Цифровой двойник" — профили, анализ, стратегии.

**Architecture:** Изменения затрагивают 4 файла: `scripts/create_full_db.py` (миграции), `backend/services/negotiation/analytics.py` (бизнес-логика), `backend/services/negotiation/prompts.py` (промпты), `backend/tests/test_negotiation_service.py` (тесты). Фронтенд не трогаем — он уже ожидает эти поля.

**Tech Stack:** Python 3.14, SQLite, pytest, unittest.mock

## Global Constraints

- Только SELECT-запросы к БД, никаких мутаций данных из тестов
- Тесты используют in-memory SQLite (см. `conftest.py`)
- Все изменения обратно совместимы — существующие тесты не ломаются
- Промпты остаются чистыми функциями (no I/O)

---

## Files Map

| Файл | Действие | Что меняется |
|------|----------|--------------|
| `scripts/create_full_db.py` | Modify | Добавить колонки в `opponent_profiles` и `negotiation_strategies` |
| `backend/services/negotiation/analytics.py` | Modify | Агрегация профиля, merge данных, кэш стратегий, фикс дубля |
| `backend/services/negotiation/prompts.py` | Modify | Обновить промпт для агрегированных данных |
| `backend/tests/test_negotiation_service.py` | Modify | Обновить fixtures, добавить тесты для новых полей |

---

### Task 1: Добавить колонки `trigger_topics` и `concession_patterns` в `opponent_profiles`

**Covers:** Bug #1 — промпт запрашивает 8 полей, БД хранит 6

**Files:**
- Modify: `scripts/create_full_db.py:546-559` — схема таблицы
- Modify: `backend/tests/test_negotiation_service.py:51-63` — fixture `db()`
- Modify: `backend/services/negotiation/analytics.py:40-53` — сохранение профиля

- [ ] **Step 1: Обновить схему в `create_full_db.py`**

В блоке `"opponent_profiles"` после `risk_tolerance TEXT` добавить:

```python
"opponent_profiles": """
    CREATE TABLE IF NOT EXISTS opponent_profiles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        opponent_id INTEGER,
        negotiation_style TEXT,
        pressure_tactics TEXT,
        weaknesses TEXT,
        strengths TEXT,
        communication_patterns TEXT,
        risk_tolerance TEXT,
        trigger_topics TEXT,
        concession_patterns TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (opponent_id) REFERENCES opponents(id)
    )
""",
```

- [ ] **Step 2: Обновить fixture `db()` в тестах**

В `test_negotiation_service.py` fixture `db()` — добавить колонки в CREATE TABLE `opponent_profiles`:

```python
conn.execute("""
    CREATE TABLE opponent_profiles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        opponent_id INTEGER NOT NULL,
        negotiation_style TEXT,
        pressure_tactics TEXT,
        weaknesses TEXT,
        strengths TEXT,
        communication_patterns TEXT,
        risk_tolerance TEXT,
        trigger_topics TEXT,
        concession_patterns TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
""")
```

- [ ] **Step 3: Обновить сохранение в `analytics.py`**

В `analyze_opponent()` (строки 40-53) добавить `trigger_topics` и `concession_patterns` в INSERT:

```python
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
```

- [ ] **Step 4: Обновить `get_profile()` для десериализации новых полей**

В `get_profile()` (строки 73-75) добавить `trigger_topics` в список полей для JSON parse:

```python
for field in ("pressure_tactics", "weaknesses", "strengths", "trigger_topics"):
    if record.get(field) and isinstance(record[field], str):
        record[field] = json.loads(record[field])
```

- [ ] **Step 5: Запустить тесты**

```bash
cd backend && python -m pytest tests/test_negotiation_service.py -v
```

Expected: все существующие тесты PASS.

- [ ] **Step 6: Commit**

```bash
git add scripts/create_full_db.py backend/services/negotiation/analytics.py backend/tests/test_negotiation_service.py
git commit -m "fix: add trigger_topics and concession_patterns columns to opponent_profiles"
```

---

### Task 2: Агрегация профиля вместо перезаписи

**Covers:** Bug #2 — DELETE старых профилей при повторном анализе

**Files:**
- Modify: `backend/services/negotiation/analytics.py:14-60` — `analyze_opponent()`

- [ ] **Step 1: Написать тест на агрегацию**

В `test_negotiation_service.py` класс `TestAnalytics` добавить:

```python
def test_analyze_opponent_preserves_old_transcripts(self, svc, db, monkeypatch):
    """Re-analyzing should include ALL transcripts, not just new ones."""
    oid = svc.create_opponent("A", "Роль", "Компания")
    # First negotiation with transcript
    nid1 = svc.create_negotiation(oid, "2025-01-01", "Встреча 1")
    db.execute(
        "INSERT INTO audio_recordings (negotiation_id, file_path, format, transcription_status) VALUES (?, 't1.wav', 'wav', 'completed')",
        (nid1,),
    )
    db.execute(
        "INSERT INTO transcripts (recording_id, text, language, word_count) VALUES (1, 'Первая встреча: обсудили цену.', 'ru', 5)",
    )
    db.commit()

    # First analysis
    mock_profile = {
        "negotiation_style": "aggressive",
        "pressure_tactics": ["time pressure"],
        "weaknesses": ["needs volume"],
        "strengths": ["market knowledge"],
        "communication_patterns": "direct",
        "risk_tolerance": "high",
        "trigger_topics": ["competitors"],
        "concession_patterns": "concedes after 3 rounds",
    }
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = json.dumps(mock_profile)
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = mock_response
    monkeypatch.setattr("backend.services.openai_client.get_client", lambda: mock_client)
    monkeypatch.setattr("backend.services.openai_client.get_model", lambda: "gpt-4o")

    svc.analyze_opponent(oid)

    # Add second negotiation with transcript
    nid2 = svc.create_negotiation(oid, "2025-02-01", "Встреча 2")
    db.execute(
        "INSERT INTO audio_recordings (negotiation_id, file_path, format, transcription_status) VALUES (?, 't2.wav', 'wav', 'completed')",
        (nid2,),
    )
    db.execute(
        "INSERT INTO transcripts (recording_id, text, language, word_count) VALUES (2, 'Вторая встреча: давление на объём.', 'ru', 5)",
    )
    db.commit()

    # Re-analyze — should combine both transcripts
    svc.analyze_opponent(oid)

    # Check that the prompt received BOTH transcripts
    call_args = mock_client.chat.completions.create.call_args
    prompt_content = call_args[1]["messages"][0]["content"]
    assert "Первая встреча" in prompt_content
    assert "Вторая встреча" in prompt_content
```

- [ ] **Step 2: Запустить тест — убедиться что FAIL**

```bash
cd backend && python -m pytest tests/test_negotiation_service.py::TestAnalytics::test_analyze_opponent_preserves_old_transcripts -v
```

Expected: FAIL — prompt contains only second transcript (old behavior deletes first).

- [ ] **Step 3: Переписать `analyze_opponent()`**

Заменить метод целиком. Ключевое изменение: убрать DELETE, агрегировать ВСЕ стенограммы:

```python
def analyze_opponent(self, opponent_id: int) -> dict:
    from ..openai_client import get_client, get_model
    with get_conn() as conn:
        conn.row_factory = None
        # Aggregate ALL transcripts for this opponent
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

    client = get_client()
    prompt = prompts.opponent_analysis(combined_text)

    response = client.chat.completions.create(
        model=get_model(),
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )
    profile = json.loads(response.choices[0].message.content)

    with get_conn() as conn:
        # Delete old profile, insert new aggregated one
        conn.execute(
            "DELETE FROM opponent_profiles WHERE opponent_id = ?",
            (opponent_id,),
        )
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
```

- [ ] **Step 4: Запустить тест — PASS**

```bash
cd backend && python -m pytest tests/test_negotiation_service.py::TestAnalytics::test_analyze_opponent_preserves_old_transcripts -v
```

Expected: PASS.

- [ ] **Step 5: Запустить все тесты**

```bash
cd backend && python -m pytest tests/test_negotiation_service.py -v
```

Expected: все PASS.

- [ ] **Step 6: Commit**

```bash
git add backend/services/negotiation/analytics.py backend/tests/test_negotiation_service.py
git commit -m "fix: aggregate all transcripts on re-analyze instead of overwriting profile"
```

---

### Task 3: Подмешивать данные `negotiations` в анализ

**Covers:** Bug #3 — GPT не знает результатов встреч и заметок

**Files:**
- Modify: `backend/services/negotiation/analytics.py` — `analyze_opponent()`
- Modify: `backend/services/negotiation/prompts.py` — `opponent_analysis()`

- [ ] **Step 1: Написать тест**

В `TestAnalytics` добавить:

```python
def test_analyze_includes_negotiation_data(self, svc, db, monkeypatch):
    """Analysis should include negotiation outcomes and notes, not just transcripts."""
    oid = svc.create_opponent("A", "Роль", "Компания")
    nid = svc.create_negotiation(oid, "2025-01-01", "Торг о цене", our_goals="Снизить на 5%", outcome="Договорились на 3%", notes="Злился на тему конкурентов")
    db.execute(
        "INSERT INTO audio_recordings (negotiation_id, file_path, format, transcription_status) VALUES (?, 't.wav', 'wav', 'completed')",
        (nid,),
    )
    db.execute(
        "INSERT INTO transcripts (recording_id, text, language, word_count) VALUES (1, 'Текст стенограммы.', 'ru', 3)",
    )
    db.commit()

    mock_profile = {"negotiation_style": "mixed", "pressure_tactics": [], "weaknesses": [], "strengths": [], "communication_patterns": "calm", "risk_tolerance": "medium", "trigger_topics": [], "concession_patterns": ""}
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = json.dumps(mock_profile)
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = mock_response
    monkeypatch.setattr("backend.services.openai_client.get_client", lambda: mock_client)
    monkeypatch.setattr("backend.services.openai_client.get_model", lambda: "gpt-4o")

    svc.analyze_opponent(oid)

    call_args = mock_client.chat.completions.create.call_args
    prompt = call_args[1]["messages"][0]["content"]
    assert "Торг о цене" in prompt
    assert "Снизить на 5%" in prompt
    assert "Договорились на 3%" in prompt
    assert "Злился на тему конкурентов" in prompt
```

- [ ] **Step 2: Запустить тест — FAIL**

```bash
cd backend && python -m pytest tests/test_negotiation_service.py::TestAnalytics::test_analyze_includes_negotiation_data -v
```

Expected: FAIL — prompt doesn't contain negotiation data.

- [ ] **Step 3: Обновить `opponent_analysis()` в `prompts.py`**

Принимать дополнительный параметр `context`:

```python
def opponent_analysis(transcript: str, context: str = "") -> str:
    """Analyze negotiation transcript → behavioral profile JSON."""
    return f"""Analyze this negotiation transcript and extract the opponent's behavioral profile.

Transcript:
{transcript[:8000]}

{context}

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
```

- [ ] **Step 4: Обновить `analyze_opponent()` в `analytics.py`**

После получения `combined_text`, добавить сбор данных переговоров:

```python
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

        # Collect negotiation context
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
    # ... rest unchanged
```

- [ ] **Step 5: Запустить тесты**

```bash
cd backend && python -m pytest tests/test_negotiation_service.py -v
```

Expected: все PASS.

- [ ] **Step 6: Commit**

```bash
git add backend/services/negotiation/analytics.py backend/services/negotiation/prompts.py backend/tests/test_negotiation_service.py
git commit -m "fix: include negotiation outcomes and notes in opponent analysis"
```

---

### Task 4: Убрать дубль запроса в `get_recommendations`

**Covers:** Bug #4 — двойной fetch профиля

**Files:**
- Modify: `backend/services/negotiation/analytics.py:133-181` — `get_recommendations()`

- [ ] **Step 1: Удалить дублирующий запрос**

В `get_recommendations()` удалить строки 143-146 (первый `profile = conn.execute(...)`) и оставить только второй fetch через `prof_cur`:

```python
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
```

- [ ] **Step 2: Запустить тесты**

```bash
cd backend && python -m pytest tests/test_negotiation_service.py::TestAnalytics -v
```

Expected: все PASS.

- [ ] **Step 3: Commit**

```bash
git add backend/services/negotiation/analytics.py
git commit -m "fix: remove duplicate profile query in get_recommendations"
```

---

### Task 5: Добавить `key_arguments` и `topics_to_avoid` в `negotiation_strategies`

**Covers:** Bug #5 — GPT генерирует 6 полей, БД хранит 4, два теряются

**Files:**
- Modify: `scripts/create_full_db.py:561-571` — схема таблицы
- Modify: `backend/tests/test_negotiation_service.py:99-109` — fixture `db()`
- Modify: `backend/services/negotiation/analytics.py:78-131` — `get_strategy()`

- [ ] **Step 1: Обновить схему в `create_full_db.py`**

```python
"negotiation_strategies": """
    CREATE TABLE IF NOT EXISTS negotiation_strategies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        opponent_id INTEGER,
        scenario TEXT,
        recommended_approach TEXT,
        dos_and_donts TEXT,
        opening_lines TEXT,
        concessions_strategy TEXT,
        key_arguments TEXT,
        topics_to_avoid TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (opponent_id) REFERENCES opponents(id)
    )
""",
```

- [ ] **Step 2: Обновить fixture `db()` в тестах**

```python
conn.execute("""
    CREATE TABLE negotiation_strategies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        opponent_id INTEGER NOT NULL,
        scenario TEXT,
        recommended_approach TEXT,
        dos_and_donts TEXT,
        opening_lines TEXT,
        concessions_strategy TEXT,
        key_arguments TEXT,
        topics_to_avoid TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
""")
```

- [ ] **Step 3: Обновить `get_strategy()` — сохранять все поля**

В `get_strategy()` (строки 115-130) обновить INSERT:

```python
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
```

- [ ] **Step 4: Обновить тест `test_get_strategy_success`**

Проверить что `key_arguments` и `topics_to_avoid` сохраняются:

```python
def test_get_strategy_success(self, svc, db, monkeypatch):
    oid = svc.create_opponent("A", "Роль", "Компания")
    db.execute(
        "INSERT INTO opponent_profiles (opponent_id, negotiation_style, pressure_tactics, weaknesses, strengths, communication_patterns, risk_tolerance) VALUES (?, 'collaborative', '[\"silence\"]', '[\"indecisive\"]', '[\"patient\"]', 'calm', 'low')",
        (oid,),
    )
    db.commit()

    mock_strategy = {
        "recommended_approach": "Use collaborative framing",
        "dos_and_donts": {"do": ["listen"], "dont": ["rush"]},
        "opening_lines": "Let's find common ground",
        "concessions_strategy": "Concede on timeline, hold on price",
        "key_arguments": ["quality advantage"],
        "topics_to_avoid": ["competitor names"],
    }
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = json.dumps(mock_strategy)
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = mock_response
    monkeypatch.setattr("backend.services.openai_client.get_client", lambda: mock_client)
    monkeypatch.setattr("backend.services.openai_client.get_model", lambda: "gpt-4o")

    result = svc.get_strategy(oid, our_goals="снизить цену на 5%")
    assert result["recommended_approach"] == "Use collaborative framing"
    assert "listen" in result["dos_and_donts"]["do"]
    assert "quality advantage" in result["key_arguments"]
    assert "competitor names" in result["topics_to_avoid"]

    # Verify saved to DB
    saved = db.execute(
        "SELECT key_arguments, topics_to_avoid FROM negotiation_strategies WHERE opponent_id = ?",
        (oid,),
    ).fetchone()
    assert "quality advantage" in json.loads(saved[0])
    assert "competitor names" in json.loads(saved[1])
```

- [ ] **Step 5: Запустить тесты**

```bash
cd backend && python -m pytest tests/test_negotiation_service.py -v
```

Expected: все PASS.

- [ ] **Step 6: Commit**

```bash
git add scripts/create_full_db.py backend/services/negotiation/analytics.py backend/tests/test_negotiation_service.py
git commit -m "fix: persist key_arguments and topics_to_avoid in negotiation_strategies"
```

---

### Task 6: Кэширование стратегий — отдавать из БД

**Covers:** Bug #6 — эндпоинт每次都 генерирует стратегию через GPT

**Files:**
- Modify: `backend/services/negotiation/analytics.py:78-131` — `get_strategy()`

- [ ] **Step 1: Написать тест на кэш**

В `TestAnalytics` добавить:

```python
def test_get_strategy_returns_cached(self, svc, db, monkeypatch):
    """Second call should return from DB without calling GPT."""
    oid = svc.create_opponent("A", "Роль", "Компания")
    db.execute(
        "INSERT INTO opponent_profiles (opponent_id, negotiation_style, pressure_tactics, weaknesses, strengths, communication_patterns, risk_tolerance) VALUES (?, 'collaborative', '[]', '[]', '[]', 'calm', 'low')",
        (oid,),
    )
    # Pre-populate strategy in DB
    db.execute(
        """INSERT INTO negotiation_strategies
            (opponent_id, scenario, recommended_approach, dos_and_donts, opening_lines, concessions_strategy, key_arguments, topics_to_avoid)
        VALUES (?, 'general', 'Be collaborative', '{}', 'Hello', 'Hold price', '[]', '[]')""",
        (oid,),
    )
    db.commit()

    mock_client = MagicMock()
    monkeypatch.setattr("backend.services.openai_client.get_client", lambda: mock_client)
    monkeypatch.setattr("backend.services.openai_client.get_model", lambda: "gpt-4o")

    result = svc.get_strategy(oid)
    assert result["recommended_approach"] == "Be collaborative"
    # GPT should NOT be called
    mock_client.chat.completions.create.assert_not_called()
```

- [ ] **Step 2: Запустить тест — FAIL**

```bash
cd backend && python -m pytest tests/test_negotiation_service.py::TestAnalytics::test_get_strategy_returns_cached -v
```

Expected: FAIL — `get_strategy()` always calls GPT.

- [ ] **Step 3: Переписать `get_strategy()` с кэшем**

```python
def get_strategy(self, opponent_id: int, our_goals: str | None = None, force_regenerate: bool = False) -> dict:
    from ..openai_client import get_client, get_model
    with get_conn() as conn:
        conn.row_factory = None
        opp_cur = conn.execute("SELECT name FROM opponents WHERE id = ?", (opponent_id,))
        opp = opp_cur.fetchone()
        if not opp:
            raise NotFoundError(f"Opponent {opponent_id} not found")

        # Try cached strategy first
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
```

- [ ] **Step 4: Запустить тесты**

```bash
cd backend && python -m pytest tests/test_negotiation_service.py -v
```

Expected: все PASS.

- [ ] **Step 5: Commit**

```bash
git add backend/services/negotiation/analytics.py backend/tests/test_negotiation_service.py
git commit -m "fix: cache negotiation strategies in DB, add force_regenerate flag"
```

---

## Verification Checklist

После всех 6 тасков:

- [ ] `cd backend && python -m pytest tests/test_negotiation_service.py -v` — все тесты PASS
- [ ] `cd backend && python -m pytest tests/ -v` — полный suite PASS
- [ ] Проверить что `scripts/create_full_db.py` создаёт таблицы с новыми колонками
- [ ] Проверить что фронтенд `OpponentDetail.tsx` корректно отображает новые поля (trigger_topics, concession_patterns, key_arguments, topics_to_avoid)

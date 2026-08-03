# Knowledge Layer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use compose:subagent (recommended) or compose:execute to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Добавить слой знаний — заметки к встречам (`opponent_notes`) и эталонные примеры (`reference_examples`) с интеграцией в тренажёр.

**Architecture:** Две новые таблицы в SQLite. Notes — CRUD через новый миксин `KnowledgeBase`. Reference examples — AI предлагает кандидатов из стенограмм, человек подтверждает. Оба слоя интегрируются в промпты тренажёра.

**Tech Stack:** Python 3.14, SQLite, pytest, FastAPI, GPT-4o

## Global Constraints

- Тесты используют in-memory SQLite (см. `conftest.py`)
- Промпты остаются чистыми функциями (no I/O)
- Обратно совместимо — существующие тесты не ломаются
- Только SELECT-запросы к БД из тестов

---

## Files Map

| Файл | Действие | Что |
|------|----------|-----|
| `scripts/create_full_db.py` | Modify | 2 новые таблицы |
| `backend/services/negotiation/knowledge.py` | **Create** | Миксин: notes CRUD, aggregate, AI summary, reference examples |
| `backend/services/negotiation/__init__.py` | Modify | Добавить KnowledgeBase в наследование |
| `backend/services/negotiation/prompts.py` | Modify | Новые промпты: notes_summary, find_examples |
| `backend/services/negotiation/training.py` | Modify | Интеграция примеров в coach_hint и session_evaluation |
| `backend/routers/negotiations.py` | Modify | Новые эндпоинты для notes и reference_examples |
| `backend/tests/test_negotiation_service.py` | Modify | Тесты для KnowledgeBase |

---

### Task 1: Таблица `opponent_notes` + CRUD

**Files:**
- Modify: `scripts/create_full_db.py` — новая таблица
- Create: `backend/services/negotiation/knowledge.py` — миксин с CRUD
- Modify: `backend/services/negotiation/__init__.py` — добавить в наследование
- Modify: `backend/tests/test_negotiation_service.py` — fixture + тесты

- [ ] **Step 1: Добавить таблицу в `create_full_db.py`**

```python
"opponent_notes": """
    CREATE TABLE IF NOT EXISTS opponent_notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        negotiation_id INTEGER NOT NULL,
        author TEXT NOT NULL,
        text TEXT NOT NULL,
        category TEXT DEFAULT 'insight',
        sentiment REAL,
        importance INTEGER DEFAULT 3,
        linked_segment_id INTEGER,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (negotiation_id) REFERENCES negotiations(id),
        FOREIGN KEY (linked_segment_id) REFERENCES transcript_segments(id)
    )
""",
```

- [ ] **Step 2: Создать `backend/services/negotiation/knowledge.py`**

```python
"""Knowledge layer — notes and reference examples."""
from __future__ import annotations

import json

from ..db import get_conn, row_to_dict
from .exceptions import NotFoundError, ValidationError


class KnowledgeBase:
    """Opponent notes CRUD, aggregation, and reference examples."""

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
```

- [ ] **Step 3: Добавить KnowledgeBase в `__init__.py`**

```python
from .knowledge import KnowledgeBase

class NegotiationService(
    OpponentCatalog,
    NegotiationCatalog,
    AudioPipeline,
    OpponentAnalytics,
    TrainingEngine,
    TtsMixin,
    KnowledgeBase,
):
```

- [ ] **Step 4: Добавить fixture и тесты**

В fixture `db()` добавить CREATE TABLE `opponent_notes`. В `TestAnalytics` (или новый класс `TestKnowledge`) добавить:

```python
class TestKnowledge:
    def test_add_and_list_notes(self, svc, db):
        oid = svc.create_opponent("A", "Роль", "Компания")
        nid = svc.create_negotiation(oid, "2025-01-01", "Тема")
        note_id = svc.add_note(nid, "Иван", "Он злится на тему объёмов", "trigger", sentiment=-0.5, importance=4)
        notes = svc.list_notes(nid)
        assert len(notes) == 1
        assert notes[0]["author"] == "Иван"
        assert notes[0]["category"] == "trigger"
        assert notes[0]["importance"] == 4

    def test_get_note(self, svc, db):
        oid = svc.create_opponent("A", "Роль", "Компания")
        nid = svc.create_negotiation(oid, "2025-01-01", "Тема")
        note_id = svc.add_note(nid, "Иван", "Текст")
        note = svc.get_note(note_id)
        assert note["text"] == "Текст"

    def test_delete_note(self, svc, db):
        oid = svc.create_opponent("A", "Роль", "Компания")
        nid = svc.create_negotiation(oid, "2025-01-01", "Тема")
        note_id = svc.add_note(nid, "Иван", "Текст")
        svc.delete_note(note_id)
        with pytest.raises(NotFoundError):
            svc.get_note(note_id)

    def test_aggregate_notes(self, svc, db):
        oid = svc.create_opponent("A", "Роль", "Компания")
        nid1 = svc.create_negotiation(oid, "2025-01-01", "Встреча 1")
        nid2 = svc.create_negotiation(oid, "2025-02-01", "Встреча 2")
        svc.add_note(nid1, "Иван", "Заметка 1", importance=5)
        svc.add_note(nid2, "Пётр", "Заметка 2", importance=3)
        result = svc.aggregate_notes(oid)
        assert "Заметка 1" in result
        assert "Заметка 2" in result
        assert "Встреча 1" in result

    def test_add_note_empty_text_raises(self, svc, db):
        oid = svc.create_opponent("A", "Роль", "Компания")
        nid = svc.create_negotiation(oid, "2025-01-01", "Тема")
        with pytest.raises(ValidationError):
            svc.add_note(nid, "Иван", "")

    def test_list_notes_empty(self, svc):
        assert svc.list_notes(999) == []
```

- [ ] **Step 5: Запустить тесты**

```bash
cd backend && python -m pytest tests/test_negotiation_service.py -v
```

- [ ] **Step 6: Commit**

```bash
git add scripts/create_full_db.py backend/services/negotiation/knowledge.py backend/services/negotiation/__init__.py backend/tests/test_negotiation_service.py
git commit -m "feat: add opponent_notes table and CRUD via KnowledgeBase mixin"
```

---

### Task 2: Эндпоинты для notes

**Files:**
- Modify: `backend/routers/negotiations.py` — новые routes

- [ ] **Step 1: Добавить эндпоинты**

В negotiations.py, после существующих routes:

```python
# ── Notes ────────────────────────────────────────────────────────────────────

@router.post("/notes")
def add_note(
    negotiation_id: int,
    author: str,
    text: str,
    category: str = "insight",
    sentiment: float | None = None,
    importance: int = 3,
    linked_segment_id: int | None = None,
):
    try:
        nid = svc.add_note(negotiation_id, author, text, category, sentiment, importance, linked_segment_id)
        return {"id": nid, "message": "Created"}
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.get("/notes/{negotiation_id}")
def list_notes(negotiation_id: int):
    return {"notes": svc.list_notes(negotiation_id)}


@router.delete("/notes/{note_id}")
def delete_note(note_id: int):
    try:
        svc.delete_note(note_id)
        return {"message": "Deleted"}
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/opponents/{opponent_id}/notes-aggregate")
def aggregate_notes(opponent_id: int):
    return {"aggregate": svc.aggregate_notes(opponent_id)}
```

- [ ] **Step 2: Запустить тесты**

```bash
cd backend && python -m pytest tests/test_negotiations.py -v
```

- [ ] **Step 3: Commit**

```bash
git add backend/routers/negotiations.py
git commit -m "feat: add notes API endpoints"
```

---

### Task 3: AI-саммари заметок

**Files:**
- Modify: `backend/services/negotiation/prompts.py` — новый промпт
- Modify: `backend/services/negotiation/knowledge.py` — метод `get_notes_summary`
- Modify: `backend/routers/negotiations.py` — эндпоинт

- [ ] **Step 1: Добавить промпт в `prompts.py`**

```python
def notes_summary(opponent_name: str, notes_text: str) -> str:
    """AI summary of accumulated notes about an opponent."""
    return f"""Ты — аналитик по переговорам. Сделай краткую аналитическую сводку по заметкам об оппоненте {opponent_name}.

Заметки:
{notes_text[:6000}

Выдели:
1. Ключевые инсайты (что мы знаем об этом человеке)
2. Тренды (что меняется со временем)
3. Триггеры (что вызывает реакцию)
4. Рекомендации (что делать на следующей встрече)

Формат: структурированный текст с заголовками."""
```

- [ ] **Step 2: Добавить метод `get_notes_summary` в `knowledge.py`**

```python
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
```

- [ ] **Step 3: Добавить эндпоинт**

```python
@router.get("/opponents/{opponent_id}/notes-summary")
def notes_summary(opponent_id: int):
    try:
        return {"summary": svc.get_notes_summary(opponent_id)}
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
```

- [ ] **Step 4: Добавить тест**

```python
def test_get_notes_summary(self, svc, db, monkeypatch):
    oid = svc.create_opponent("A", "Роль", "Компания")
    nid = svc.create_negotiation(oid, "2025-01-01", "Тема")
    svc.add_note(nid, "Иван", "Заметка для саммари")

    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = "1. Ключевой инсайт: ..."
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = mock_response
    monkeypatch.setattr("backend.services.openai_client.get_client", lambda: mock_client)
    monkeypatch.setattr("backend.services.openai_client.get_model", lambda: "gpt-4o")

    result = svc.get_notes_summary(oid)
    assert "инсайт" in result.lower()
```

- [ ] **Step 5: Запустить тесты**

```bash
cd backend && python -m pytest tests/test_negotiation_service.py -v
```

- [ ] **Step 6: Commit**

```bash
git add backend/services/negotiation/prompts.py backend/services/negotiation/knowledge.py backend/routers/negotiations.py backend/tests/test_negotiation_service.py
git commit -m "feat: add AI-powered notes summary for opponents"
```

---

### Task 4: Таблица `reference_examples` + CRUD

**Files:**
- Modify: `scripts/create_full_db.py` — новая таблица
- Modify: `backend/services/negotiation/knowledge.py` — методы для examples
- Modify: `backend/tests/test_negotiation_service.py` — fixture + тесты

- [ ] **Step 1: Добавить таблицу в `create_full_db.py`**

```python
"reference_examples": """
    CREATE TABLE IF NOT EXISTS reference_examples (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        opponent_id INTEGER,
        transcript_segment_id INTEGER,
        context TEXT,
        action TEXT NOT NULL,
        outcome TEXT,
        tags TEXT,
        confirmed_by TEXT,
        is_confirmed INTEGER DEFAULT 0,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (opponent_id) REFERENCES opponents(id),
        FOREIGN KEY (transcript_segment_id) REFERENCES transcript_segments(id)
    )
""",
```

- [ ] **Step 2: Добавить методы в `knowledge.py`**

```python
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
```

- [ ] **Step 3: Добавить fixture и тесты**

В fixture `db()` добавить CREATE TABLE `reference_examples`. Добавить тесты:

```python
class TestReferenceExamples:
    def test_propose_and_confirm(self, svc, db):
        oid = svc.create_opponent("A", "Роль", "Компания")
        ex_id = svc.propose_example(oid, "Использовал тишину как инструмент", outcome="Опонент снизил цену", tags=["silence", "pressure"])
        examples = svc.list_examples(oid, confirmed_only=True)
        assert len(examples) == 0  # not confirmed yet
        svc.confirm_example(ex_id, "Иван")
        examples = svc.list_examples(oid, confirmed_only=True)
        assert len(examples) == 1
        assert examples[0]["confirmed_by"] == "Иван"

    def test_list_unconfirmed(self, svc, db):
        oid = svc.create_opponent("A", "Роль", "Компания")
        svc.propose_example(oid, "Действие")
        examples = svc.list_examples(oid, confirmed_only=False)
        assert len(examples) == 1

    def test_delete_example(self, svc, db):
        oid = svc.create_opponent("A", "Роль", "Компания")
        ex_id = svc.propose_example(oid, "Действие")
        svc.delete_example(ex_id)
        assert svc.list_examples(oid, confirmed_only=False) == []

    def test_get_examples_context(self, svc, db):
        oid = svc.create_opponent("A", "Роль", "Компания")
        ex_id = svc.propose_example(oid, "Использовал тишину", outcome="Скидка 3%", tags=["silence"])
        svc.confirm_example(ex_id, "Иван")
        ctx = svc.get_examples_context(oid)
        assert "тишину" in ctx
        assert "Скидка 3%" in ctx

    def test_get_examples_context_empty(self, svc):
        assert svc.get_examples_context(999) == ""
```

- [ ] **Step 4: Запустить тесты**

```bash
cd backend && python -m pytest tests/test_negotiation_service.py -v
```

- [ ] **Step 5: Commit**

```bash
git add scripts/create_full_db.py backend/services/negotiation/knowledge.py backend/tests/test_negotiation_service.py
git commit -m "feat: add reference_examples table and CRUD"
```

---

### Task 5: Интеграция эталонных примеров в `coach_hint` и `session_evaluation`

**Files:**
- Modify: `backend/services/negotiation/training.py` — `get_hint()` и `evaluate_training()`
- Modify: `backend/services/negotiation/prompts.py` — обновить промпты

- [ ] **Step 1: Обновить `coach_hint()` в `prompts.py`**

Добавить параметр `examples_context`:

```python
def coach_hint(profile: dict, conversation: str, examples_context: str = "") -> str:
    """Generate a single tactical hint during training."""
    return f"""Ты — тренер по переговорам. Дай ОДНУ краткую подсказку (1-2 предложения) закупщику.

Профиль оппонента: стиль={profile.get('negotiation_style')}, тактики={profile.get('pressure_tactics')}, слабости={profile.get('weaknesses')}

{examples_context}

Последние реплики:
{conversation}

Подсказка должна быть конкретной: что делать сейчас, чего избегать, какую тактику применить.
Если есть релевантные примеры успешного поведения — используй их.
Верни ТОЛЬКО текст подсказки, без JSON и форматирования."""
```

- [ ] **Step 2: Обновить `session_evaluation()` в `prompts.py`**

Добавить параметр `examples_context`:

```python
def session_evaluation(conversation: str, examples_context: str = "") -> str:
    """Evaluate a training session → scores JSON."""
    return f"""Evaluate this negotiation training session.

Dialogue:
{conversation[:6000]}

{examples_context}

Rate 1-10:
- tactic_score: tactic usage
- argument_score: argument strength
- goal_achievement: goal attainment
- overall_score: overall performance
- strengths: what was good
- improvements: what to improve
- recommendations: recommendations before real meeting

If reference examples are provided, compare the user's behavior against them.
Return ONLY valid JSON."""
```

- [ ] **Step 3: Обновить `get_hint()` в `training.py`**

```python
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
```

- [ ] **Step 4: Обновить `evaluate_training()` в `training.py`**

В `evaluate_training()`, перед вызовом GPT, получить examples_context:

```python
examples_context = self.get_examples_context(session["opponent_id"])
prompt = prompts.session_evaluation(conversation, examples_context)
```

- [ ] **Step 5: Добавить тесты**

```python
def test_get_hint_with_examples(self, svc, db, monkeypatch):
    oid = svc.create_opponent("A", "Роль", "Компания")
    db.execute(
        "INSERT INTO opponent_profiles (opponent_id, negotiation_style, pressure_tactics, weaknesses, strengths, communication_patterns, risk_tolerance) VALUES (?, 'aggressive', '[]', '[]', '[]', 'direct', 'high')",
        (oid,),
    )
    db.execute(
        "INSERT INTO simulation_sessions (id, opponent_id, scenario, messages) VALUES ('sess-hint', ?, 'test', '[{\"role\":\"user\",\"content\":\"start\"},{\"role\":\"assistant\",\"content\":\"hello\"}]')",
        (oid,),
    )
    db.commit()

    # Add confirmed example
    ex_id = svc.propose_example(oid, "Использовал тишину", tags=["silence"])
    svc.confirm_example(ex_id, "Иван")

    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = "Попробуйте использовать тишину."
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = mock_response
    monkeypatch.setattr("backend.services.openai_client.get_client", lambda: mock_client)
    monkeypatch.setattr("backend.services.openai_client.get_model", lambda: "gpt-4o")

    hint = svc.get_hint("sess-hint", oid)
    assert len(hint) > 0
    # Verify examples were included in prompt
    call_args = mock_client.chat.completions.create.call_args
    prompt = call_args[1]["messages"][0]["content"]
    assert "тишину" in prompt
```

- [ ] **Step 6: Запустить тесты**

```bash
cd backend && python -m pytest tests/test_negotiation_service.py -v
```

- [ ] **Step 7: Commit**

```bash
git add backend/services/negotiation/prompts.py backend/services/negotiation/training.py backend/tests/test_negotiation_service.py
git commit -m "feat: integrate reference examples into coach hints and session evaluation"
```

---

### Task 6: Эндпоинты для reference_examples

**Files:**
- Modify: `backend/routers/negotiations.py` — новые routes

- [ ] **Step 1: Добавить эндпоинты**

```python
# ── Reference Examples ───────────────────────────────────────────────────────

@router.post("/examples")
def propose_example(
    opponent_id: int,
    action: str,
    context: str | None = None,
    outcome: str | None = None,
    tags: str | None = None,
    transcript_segment_id: int | None = None,
):
    tag_list = [t.strip() for t in (tags or "").split(",") if t.strip()] or None
    eid = svc.propose_example(opponent_id, action, context, outcome, tag_list, transcript_segment_id)
    return {"id": eid, "message": "Proposed"}


@router.post("/examples/{example_id}/confirm")
def confirm_example(example_id: int, confirmed_by: str):
    try:
        svc.confirm_example(example_id, confirmed_by)
        return {"message": "Confirmed"}
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/opponents/{opponent_id}/examples")
def list_examples(opponent_id: int, confirmed_only: bool = True):
    return {"examples": svc.list_examples(opponent_id, confirmed_only)}


@router.delete("/examples/{example_id}")
def delete_example(example_id: int):
    try:
        svc.delete_example(example_id)
        return {"message": "Deleted"}
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
```

- [ ] **Step 2: Запустить тесты**

```bash
cd backend && python -m pytest tests/test_negotiations.py -v
```

- [ ] **Step 3: Commit**

```bash
git add backend/routers/negotiations.py
git commit -m "feat: add reference examples API endpoints"
```

---

## Verification Checklist

- [ ] `cd backend && python -m pytest tests/test_negotiation_service.py -v` — все PASS
- [ ] `cd backend && python -m pytest tests/ -v` — полный suite PASS
- [ ] Новые эндпоинты работают через curl/httpie

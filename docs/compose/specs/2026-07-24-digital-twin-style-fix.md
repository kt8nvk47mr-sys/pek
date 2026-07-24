# Спека: Модуль «Цифровой двойник» — Аудит + Развитие

> Дата: 2026-07-24
> Статус: **Реализовано** (12/12 задач выполнены)
> Цель: Аудит безопасности/надёжности + реализация нового функционала + обновление документации

---

## [S1] Аудит — Исправления безопасности и надёжности

### 1.1 SQL Injection (критично)

**Проблема:** f-строки в SQL-запросах (`negotiations.py`)

**Решение:** Замена на параметризованные запросы через `_run_query_params()`

```python
# БЫЛО:
df = run_query(f"SELECT * FROM opponents WHERE id = {opponent_id}")

# СТАЛО:
rows = _run_query_params("SELECT * FROM opponents WHERE id = ?", (opponent_id,))
```

**Затронутые функции:**
- `get_opponent`
- `list_negotiations`
- `list_audio`
- `list_transcripts`
- `list_segments`
- `get_opponent_profile`

### 1.2 In-memory сессии

**Проблема:** `_training_sessions: dict` — сессии терялись при рестарте

**Решение:** Перенос в SQLite (таблица `simulation_sessions`)

```python
# БЫЛО:
_training_sessions: dict[str, list[dict]] = {}

# СТАЛО:
# Сохранение в simulation_sessions при start/continue
conn.execute("INSERT INTO simulation_sessions ...", (session_id, ...))
```

### 1.3 Дубли профилей

**Проблема:** `analyze_opponent` создавал дубли при повторном анализе

**Решение:** UPSERT — удаление старых профилей после вставки нового

```python
conn.execute("INSERT INTO opponent_profiles ...", ...)
conn.execute("DELETE FROM opponent_profiles WHERE opponent_id = ? AND id != last_insert_rowid()", (opponent_id,))
```

### 1.4 Whisper error handling

**Проблема:** Нет обработки ошибок API

**Решение:** try/except + статус 'failed' в БД

```python
try:
    result = transcribe_audio(file_path)
except Exception as e:
    cursor.execute("UPDATE audio_recordings SET transcription_status = 'failed' WHERE id = ?", (recording_id,))
    return {"error": f"Transcription failed: {str(e)}"}
```

---

## [S2] Мок-данные

### Скрипт: `scripts/seed_negotiations.py`

| Тип | Количество | Описание |
|-----|------------|----------|
| Оппоненты | 5 | Разные стили (aggressive, collaborative, mixed, passive) |
| Встречи | 8 | Разные темы и исходы |
| Профили | 3 | Петров, Сидорова, Волков |
| Стратегии | 2 | Петров, Сидорова |
| Стенограммы | 2 | С сегментами и sentiment |

**Статус:** Данные уже в БД (8 оппонентов), скрипт пропущен.

---

## [S3] История тренировок

### Эндпоинты

| Метод | Путь | Назначение |
|-------|------|------------|
| GET | `/api/negotiations/training/history` | Список сессий (фильтр по opponent_id, пагинация) |
| GET | `/api/negotiations/training/stats` | Статистика (всего, средний балл, лучший) |
| GET | `/api/negotiations/training/leaderboard` | Лидерборд по opponents |
| GET | `/api/negotiations/training/history/{id}` | Детали сессии (чат-лог + оценка) |

### Архивация

Сессии старше 6 месяцев удаляются автоматически после каждой оценки.

```python
def archive_old_training_sessions():
    conn.execute("""
        DELETE FROM simulation_sessions
        WHERE created_at < datetime('now', '-6 months')
        AND score IS NOT NULL
    """)
```

---

## [S4] Геймификация

### Таблицы

| Таблица | Назначение |
|---------|------------|
| `achievements` | Разблокированные ачивки |
| `user_levels` | Уровни, опыт, статистика |

### Ачивки (14)

| Тип | Название | Условие | Очки |
|-----|----------|---------|------|
| first_session | Первая тренировка | Завершить 1 сессию | 10 |
| sessions_5 | Новичок | 5 тренировок | 25 |
| sessions_10 | Практикант | 10 тренировок | 50 |
| sessions_25 | Опытный | 25 тренировок | 100 |
| sessions_50 | Мастер | 50 тренировок | 200 |
| score_7 | Хорошая оценка | Оценка 7+ | 15 |
| score_9 | Отличная оценка | Оценка 9+ | 30 |
| score_10 | Перфекционист | Оценка 10 | 50 |
| style_aggressive | Зубр | Победить aggressive | 20 |
| style_collaborative | Дипломат | Победить collaborative | 20 |
| style_mixed | Универсал | Победить mixed | 20 |
| all_styles | Мастер стилей | Все стили | 100 |
| streak_3 | Серия из 3 | 3 сессии 7+ подряд | 30 |
| streak_5 | Серия из 5 | 5 сессий 7+ подряд | 75 |

### Уровни (20)

Опыт начисляется: `int(оценка * 10)` за сессию.

| Ур. | Название | Опыт |
|-----|----------|------|
| 1-2 | Новичок | 0-50 |
| 3-5 | Практикант | 150-500 |
| 6-10 | Опытный | 750-2250 |
| 11-15 | Мастер | 2750-5250 |
| 16-20 | Эксперт | 6000-9500 |

### Эндпоинты

| Метод | Путь | Назначение |
|-------|------|------------|
| GET | `/api/negotiations/gamification/progress` | Прогресс пользователя |
| POST | `/api/negotiations/gamification/check` | Проверка ачивок после сессии |
| GET | `/api/negotiations/gamification/achievements` | Все ачивки + статус |
| GET | `/api/negotiations/gamification/levels` | Все уровни |

---

## [S5] Голосовой оппонент

### TTS-сервис: `backend/integrations/tts_service.py`

**Движок:** edge-tts (бесплатный, on-premise)

**Голоса:**
- `male` — Дмитрий (ru-RU-DmitryNeural)
- `female` — Светлана (ru-RU-SvetlanaNeural)

### Эндпоинты

| Метод | Путь | Назначение |
|-------|------|------------|
| POST | `/api/negotiations/tts/synthesize` | Синтез речи из текста |
| GET | `/api/negotiations/tts/voices` | Список голосов |

---

## [S6] Расширенное досье

### Новые эндпоинты

| Метод | Путь | Назначение |
|-------|------|------------|
| GET | `/api/negotiations/opponents/{id}/deal-history` | История сделок (из purchases/contracts) |
| GET | `/api/negotiations/opponents/compare` | Сравнение оппонентов ( IDs через запятую) |
| GET | `/api/negotiations/opponents/{id}/ai-recommendations` | AI-рекомендации (GPT) |

---

## [S7] Документация

### Обновленные файлы

| Файл | Изменения |
|------|-----------|
| `wiki/domains/digital-twin.md` | Создана — описание модуля, API, таблицы, пайплайн |
| `wiki/index.md` | Добавлена ссылка на digital-twin |
| `CLAUDE.md` | +15 роутеров, +digital twin services, +wiki секция |
| `docs/compose/specs/2026-07-24-digital-twin-style-fix.md` | Эта спека |

---

## [S8] Out of Scope

- Визуальные фиксы (ed в спеке не реализованы — это отдельная задача)
- Изменение других страниц приложения
- Новые зависимости (edge-tts добавлен как optional)

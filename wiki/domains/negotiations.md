---
title: Переговоры
type: domain
created: 2026-07-28
updated: 2026-07-28
sources:
  - scripts/create_full_db.py
  - backend/routers/negotiations.py
  - backend/tests/test_negotiation_service.py
  - frontend/src/pages/Negotiations.tsx
  - frontend/src/pages/OpponentDetail.tsx
  - frontend/src/pages/Training.tsx
tags: [переговоры, оппоненты, стенограммы, стратегии, тренировки, NLP, цифровой двойник]
---

# Переговоры

Доменная модель модуля «Цифровой двойник» — подготовка закупщиков к переговорам с поставщиками через анализ профилей, тренировку с AI-оппонентом и генерацию стратегий.

См. [[domains/digital-twin]] для архитектуры и пользовательских сценариев.

## ER-диаграмма

```mermaid
erDiagram
    opponents {
        INTEGER id PK
        INTEGER supplier_id FK
        TEXT name
        TEXT role
        TEXT company
        TEXT contact_info
        TEXT notes
        TEXT created_at
    }

    negotiations {
        INTEGER id PK
        INTEGER opponent_id FK
        TEXT date
        TEXT topic
        TEXT our_goals
        TEXT outcome
        TEXT notes
        TEXT audio_file_path
    }

    audio_recordings {
        INTEGER id PK
        INTEGER negotiation_id FK
        TEXT file_path
        INTEGER duration_sec
        TEXT format
        TEXT transcription_status
    }

    transcripts {
        INTEGER id PK
        INTEGER recording_id FK
        TEXT text
        TEXT language
        INTEGER word_count
        TEXT created_at
    }

    transcript_segments {
        INTEGER id PK
        INTEGER transcript_id FK
        TEXT speaker
        TEXT text
        REAL start_time
        REAL end_time
        TEXT sentiment
    }

    opponent_profiles {
        INTEGER id PK
        INTEGER opponent_id FK
        TEXT negotiation_style
        TEXT pressure_tactics
        TEXT weaknesses
        TEXT strengths
        TEXT communication_patterns
        TEXT risk_tolerance
        TEXT created_at
        TEXT updated_at
    }

    negotiation_strategies {
        INTEGER id PK
        INTEGER opponent_id FK
        TEXT scenario
        TEXT recommended_approach
        TEXT dos_and_donts
        TEXT opening_lines
        TEXT concessions_strategy
    }

    simulation_sessions {
        INTEGER id PK
        INTEGER user_id
        INTEGER opponent_id FK
        TEXT scenario
        TEXT messages
        REAL score
        TEXT feedback
        TEXT created_at
    }

    opponents ||--o{ negotiations : "opponent_id"
    opponents ||--o{ opponent_profiles : "opponent_id"
    opponents ||--o{ negotiation_strategies : "opponent_id"
    opponents ||--o{ simulation_sessions : "opponent_id"
    negotiations ||--o{ audio_recordings : "negotiation_id"
    audio_recordings ||--o{ transcripts : "recording_id"
    transcripts ||--o{ transcript_segments : "transcript_id"
    suppliers ||--o{ opponents : "supplier_id"
```

## Таблицы

### opponents

Каталог оппонентов — представителей поставщиков, с которыми ведутся переговоры.

| Колонка | Тип | Описание |
|---------|-----|----------|
| `id` | INTEGER PK | Идентификатор |
| `supplier_id` | INTEGER FK → `suppliers.id` | Связь с поставщиком |
| `name` | TEXT | Имя оппонента |
| `role` | TEXT | Должность (директор, менеджер, коммерческий директор) |
| `company` | TEXT | Компания |
| `contact_info` | TEXT | Контактные данные (телефон, email) |
| `notes` | TEXT | Заметки |
| `created_at` | TEXT | Дата создания |

**Связи:** → `negotiations`, `opponent_profiles`, `negotiation_strategies`, `simulation_sessions`; → `suppliers` через `supplier_id`.

### negotiations

Встречи и переговоры с оппонентами.

| Колонка | Тип | Описание |
|---------|-----|----------|
| `id` | INTEGER PK | Идентификатор |
| `opponent_id` | INTEGER FK → `opponents.id` | Оппонент |
| `date` | TEXT | Дата встречи |
| `topic` | TEXT | Тема переговоров |
| `our_goals` | TEXT | Наши цели на встречу |
| `outcome` | TEXT | Результат (success, partial, failed) |
| `notes` | TEXT | Заметки по итогам |
| `audio_file_path` | TEXT | Путь к аудиофайлу |

**Связи:** → `opponents`; ← `audio_recordings`.

### audio_recordings

Аудиозаписи переговоров для последующей расшифровки.

| Колонка | Тип | Описание |
|---------|-----|----------|
| `id` | INTEGER PK | Идентификатор |
| `negotiation_id` | INTEGER FK → `negotiations.id` | Связанная встреча |
| `file_path` | TEXT | Путь к файлу |
| `duration_sec` | INTEGER | Длительность (сек) |
| `format` | TEXT | Формат (mp3, wav, ogg) |
| `transcription_status` | TEXT | Статус: `pending`, `processing`, `completed`, `failed` |

**Связи:** → `negotiations`; ← `transcripts`.

### transcripts

Расшифровки аудиозаписей (STT через Whisper).

| Колонка | Тип | Описание |
|---------|-----|----------|
| `id` | INTEGER PK | Идентификатор |
| `recording_id` | INTEGER FK → `audio_recordings.id` | Связанная запись |
| `text` | TEXT | Полный текст стенограммы |
| `language` | TEXT | Язык (по умолчанию `ru`) |
| `word_count` | INTEGER | Количество слов |
| `created_at` | TEXT | Дата создания |

**Связи:** → `audio_recordings`; ← `transcript_segments`.

### transcript_segments

Сегменты стенограммы — реплики с указанием говорящего и тональности.

| Колонка | Тип | Описание |
|---------|-----|----------|
| `id` | INTEGER PK | Идентификатор |
| `transcript_id` | INTEGER FK → `transcripts.id` | Связанная стенограмма |
| `speaker` | TEXT | Говорящий (`us`, `opponent`) |
| `text` | TEXT | Текст реплики |
| `start_time` | REAL | Начало (сек от начала записи) |
| `end_time` | REAL | Конец (сек) |
| `sentiment` | TEXT | Тональность: `positive`, `neutral`, `negative` |

**Связи:** → `transcripts`.

### opponent_profiles

Поведенческие профили оппонентов, формируемые NLP-анализом стенограмм.

| Колонка | Тип | Описание |
|---------|-----|----------|
| `id` | INTEGER PK | Идентификатор |
| `opponent_id` | INTEGER FK → `opponents.id` | Оппонент |
| `negotiation_style` | TEXT | Стиль: `aggressive`, `collaborative`, `passive`, `mixed` |
| `pressure_tactics` | TEXT | Тактики давления (JSON-массив) |
| `weaknesses` | TEXT | Слабые стороны |
| `strengths` | TEXT | Сильные стороны |
| `communication_patterns` | TEXT | Паттерны коммуникации |
| `risk_tolerance` | TEXT | Толерантность к риску: `low`, `medium`, `high` |
| `created_at` | TEXT | Дата создания |
| `updated_at` | TEXT | Дата обновления |

**Связи:** → `opponents`.

**Стили переговоров:**

| Стиль | Тактики | Рекомендации |
|-------|---------|--------------|
| `aggressive` | ultimatum, authority_reference, scarcity | Не поддаваться давлению, уходить в данные |
| `collaborative` | data_driven, expertise | Работать фактами, искать win-win |
| `passive` | minimal engagement | Быть проактивным, задавать вопросы |
| `mixed` | varies | Адаптироваться, отслеживать переключения |

### negotiation_strategies

Рекомендуемые стратегии для каждого оппонента и сценария.

| Колонка | Тип | Описание |
|---------|-----|----------|
| `id` | INTEGER PK | Идентификатор |
| `opponent_id` | INTEGER FK → `opponents.id` | Оппонент |
| `scenario` | TEXT | Сценарий (цена, объём, условия, рекламация) |
| `recommended_approach` | TEXT | Рекомендуемый подход |
| `dos_and_donts` | TEXT | Что делать / не делать (JSON) |
| `opening_lines` | TEXT | Вступительные фразы |
| `concessions_strategy` | TEXT | Стратегия уступок |

**Связи:** → `opponents`.

### simulation_sessions

Сессии тренировок — чат-симуляция переговоров с AI-оппонентом.

| Колонка | Тип | Описание |
|---------|-----|----------|
| `id` | INTEGER PK | Идентификатор |
| `user_id` | INTEGER | Пользователь |
| `opponent_id` | INTEGER FK → `opponents.id` | Оппонент (виртуальный) |
| `scenario` | TEXT | Сценарий тренировки |
| `messages` | TEXT | JSON-массив сообщений диалога |
| `score` | REAL | Оценка сессии (0-100) |
| `feedback` | TEXT | Обратная связь от AI-тренера |
| `created_at` | TEXT | Дата создания |

**Связи:** → `opponents`.

## Бизнес-правила

1. **Один профиль на оппонента** — `opponent_profiles` содержит актуальный профиль; история сохраняется через `updated_at`.
2. **Пайплайн анализа** — аудио → расшифровка → сегментация → NLP-анализ → профиль → стратегия. Каждый шаг обновляет статус.
3. **Статусы транскрипции** — `pending` → `processing` → `completed` | `failed`. Повторная попытка при `failed`.
4. **Привязка к поставщику** — `opponents.supplier_id` связывает оппонента с [[domains/suppliers]], обеспечивая доступ к истории закупок и контрактов.
5. **Оценка тренировки** — `simulation_sessions.score` рассчитывается AI на основе: использование стратегии, соблюдение dos/donts, достижение целей.

## Ключевые SQL-запросы

### Досье оппонента с последним профилем

```sql
SELECT o.*, p.negotiation_style, p.weaknesses, p.strengths, p.risk_tolerance
FROM opponents o
LEFT JOIN opponent_profiles p ON p.opponent_id = o.id
WHERE o.id = :opponent_id;
```

### История переговоров оппонента

```sql
SELECT n.date, n.topic, n.outcome, n.notes
FROM negotiations n
WHERE n.opponent_id = :opponent_id
ORDER BY n.date DESC;
```

### Стенограммы оппонента (через встречи)

```sql
SELECT t.text, t.word_count, t.created_at
FROM transcripts t
JOIN audio_recordings ar ON ar.id = t.recording_id
JOIN negotiations n ON n.id = ar.negotiation_id
WHERE n.opponent_id = :opponent_id
ORDER BY t.created_at DESC;
```

### Сегменты с негативной тональностью

```sql
SELECT ts.speaker, ts.text, ts.sentiment, ts.start_time
FROM transcript_segments ts
JOIN transcripts t ON t.id = ts.transcript_id
JOIN audio_recordings ar ON ar.id = t.recording_id
WHERE ar.negotiation_id = :negotiation_id
  AND ts.sentiment = 'negative'
ORDER BY ts.start_time;
```

### Стратегии оппонента по сценарию

```sql
SELECT scenario, recommended_approach, dos_and_donts, opening_lines
FROM negotiation_strategies
WHERE opponent_id = :opponent_id
  AND scenario = :scenario;
```

### Средний балл тренировок пользователя

```sql
SELECT AVG(score) AS avg_score, COUNT(*) AS sessions_count
FROM simulation_sessions
WHERE user_id = :user_id;
```

### Оппоненты без профиля (требуют анализа)

```sql
SELECT o.id, o.name, o.company
FROM opponents o
LEFT JOIN opponent_profiles p ON p.opponent_id = o.id
WHERE p.id IS NULL;
```

### Распределение стилей переговоров

```sql
SELECT negotiation_style, COUNT(*) AS cnt
FROM opponent_profiles
GROUP BY negotiation_style
ORDER BY cnt DESC;
```

## Интеграция с другими модулями

| Модуль | Связь | Описание |
|--------|-------|----------|
| [[domains/suppliers]] | `opponents.supplier_id` → `suppliers.id` | Оппонент привязан к поставщику |
| [[domains/procurement]] | Логическая | Переговоры — этап тактического управления закупками |
| [[domains/pricing]] | Логическая | Результат переговоров влияет на цену контракта |
| [[domains/quality]] | Логическая | Рекламации — сценарий переговоров |

## Пайплайн данных

```
Аудиозапись встречи
    ↓ Whisper STT
Стенограмма (transcripts)
    ↓ Сегментация
Реплики (transcript_segments)
    ↓ NLP-анализ (GPT-4o)
Поведенческий профиль (opponent_profiles)
    ↓ Генерация стратегии
Рекомендации (negotiation_strategies)
    ↓ Тренировка
Сессия с AI-оппонентом (simulation_sessions)
```

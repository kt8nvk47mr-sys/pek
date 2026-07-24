---
title: Цифровой двойник
type: domain
created: 2026-07-24
updated: 2026-07-24
sources:
  - backend/routers/negotiations.py
  - frontend/src/pages/Negotiations.tsx
  - frontend/src/pages/OpponentDetail.tsx
  - frontend/src/pages/Training.tsx
tags: [цифровой двойник, переговоры, тренировка, оппоненты, NLP, AI]
---

# Цифровой двойник

## Назначение

Модуль подготовки закупщиков к переговорам с поставщиками. Включает каталог оппонентов, анализ их поведенческих профилей, тренировку с виртуальным оппонентом и рекомендации по стратегии.

## Пользовательские сценарии

1. **Прокачка скиллов** — тренировка переговорных навыков с AI-оппонентом
2. **Подготовка к встрече** — досье оппонента: стиль, тактики, слабости
3. **Формирование позиции** — стратегия, аргументы, "что говорить / не говорить"
4. **Анализ по аудиозаписи** — стенограмма, тактики, sentiment
5. **Рекомендации** — AI подсказывает лучший подход

## Архитектура

```
┌─────────────────────────────────────────────────────────────┐
│                      Frontend (React)                        │
├──────────────┬──────────────────┬───────────────────────────┤
│ Negotiations │ OpponentDetail   │ Training                  │
│ (каталог)    │ (досье, 4 вкладки)│ (чат-симуляция)          │
└──────┬───────┴────────┬─────────┴──────────┬────────────────┘
       │                │                    │
       ▼                ▼                    ▼
┌─────────────────────────────────────────────────────────────┐
│                   Backend (FastAPI)                          │
├─────────────────────────────────────────────────────────────┤
│ negotiations.py — CRUD, аудио, стенограммы, стратегия       │
└──────┬──────────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────────┐
│                      Services                                │
├──────────────┬──────────────────┬───────────────────────────┤
│ nlp_analysis │ virtual_opponent │ strategy_service          │
│ (профили)    │ (чат-симуляция)  │ (рекомендации)            │
└──────────────┴──────────────────┴───────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────────┐
│                   Integrations                               │
├─────────────────────────────────────────────────────────────┤
│ whisper_service.py — STT (Speech-to-Text)                   │
└─────────────────────────────────────────────────────────────┘
```

## Таблицы БД

| Таблица | Назначение | Ключевые поля |
|---------|------------|---------------|
| `opponents` | Каталог оппонентов | name, role, company, supplier_id |
| `negotiations` | Встречи | opponent_id, date, topic, outcome |
| `audio_recordings` | Аудиозаписи | negotiation_id, file_path, transcription_status |
| `transcripts` | Стенограммы | recording_id, text, word_count |
| `transcript_segments` | Сегменты стенограммы | transcript_id, speaker, text, sentiment |
| `opponent_profiles` | Поведенческие профили | opponent_id, negotiation_style, tactics |
| `negotiation_strategies` | Стратегии | opponent_id, scenario, approach |
| `simulation_sessions` | Сессии тренировок | opponent_id, scenario, messages, score |

## API Endpoints

| Метод | Путь | Назначение |
|-------|------|------------|
| GET | `/api/negotiations/opponents` | Список оппонентов |
| GET | `/api/negotiations/opponents/{id}` | Досье оппонента |
| POST | `/api/negotiations/opponents` | Создать оппонента |
| GET | `/api/negotiations/opponents/{id}/profile` | Профиль (NLP) |
| POST | `/api/negotiations/opponents/{id}/analyze` | Сформировать профиль |
| GET | `/api/negotiations/opponents/{id}/strategy` | Сгенерировать стратегию |
| GET | `/api/negotiations/negotiations` | Список встреч |
| POST | `/api/negotiations/negotiations` | Создать встречу |
| POST | `/api/negotiations/audio/upload` | Загрузить аудио |
| POST | `/api/negotiations/audio/{id}/transcribe` | Расшифровать (Whisper) |
| POST | `/api/negotiations/training/start` | Начать тренировку |
| POST | `/api/negotiations/training/continue` | Продолжить диалог |
| POST | `/api/negotiations/training/evaluate` | Оценить сессию |
| POST | `/api/negotiations/training/hint` | Подсказка тренера |

## Пайплайн анализа

```
Аудиозапись → Whisper (STT) → Стенограмма → NLP-анализ → Профиль → Стратегия
```

1. Загрузка аудио через `/audio/upload`
2. Расшифровка через Whisper → сохранение в `transcripts`
3. NLP-анализ стенограмм → поведенческий профиль в `opponent_profiles`
4. Генерация стратегии на основе профиля

## Стили переговоров

| Стиль | Описание | Тактики |
|-------|----------|---------|
| `aggressive` | Давление, ультиматумы | ultimatum, authority_reference, scarcity |
| `collaborative` | Партнёрство, данные | data_driven, expertise |
| `passive` | Избегание конфликтов | minimal engagement |
| `mixed` | Комбинация стилей | varies by situation |

## Компоненты Frontend

| Компонент | Файл | Назначение |
|-----------|------|------------|
| Negotiations | `Negotiations.tsx` | Каталог оппонентов, CRUD |
| OpponentDetail | `OpponentDetail.tsx` | Досье: Инфо, Профиль, Стенограммы, Стратегия |
| Training | `Training.tsx` | Чат-симуляция с AI-оппонентом |

## Зависимости

- **OpenAI GPT-4o** — NLP-анализ, генерация стратегий, виртуальный оппонент
- **Whisper API** — Speech-to-Text для аудиозаписей
- **SQLite** — хранение данных

## План развития

1. **История тренировок** — сохранение сессий, статистика, архивация 6 мес
2. **Геймификация** — баллы, уровни, ачивки, лидерборд
3. **Голосовой оппонент** — on-premise TTS + MediaRecorder API
4. **Расширенное досье** — История сделок, Сравнение, AI-рекомендации

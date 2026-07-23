# GenBI — AGENTS.md

GenBI: аналитика закупок сырья для алюминиевого производства. FastAPI + React + SQLite + OpenAI GPT-4o.

Полное описание проекта, архитектура агентов и структура: `CLAUDE.md`.

## Команды

```bash
# Backend
cd backend && uvicorn main:app --reload --port 8000

# Frontend
cd frontend && npm run dev          # порт 3000, proxy /api → :8000

# Тесты
cd backend && python -m pytest tests/ -v

# Frontend сборка
cd frontend && npm run build        # tsc + vite build

# Lint / format (frontend)
cd frontend && npm run lint
cd frontend && npm run format

# Генерация данных
python generate_data.py

# Полный запуск (Windows / Linux)
./start.bat   # или   ./start.sh
```

## Архитектура

- **Backend**: `backend/main.py` — точка входа. 15 роутеров под `/api/`. `.env` загружается из корня проекта.
- **Frontend**: `frontend/src/App.tsx` — маршрутизация. Vite проксирует `/api` на `:8000`.
- **БД**: SQLite, файл `pitch_bi.db` в корне. Создание: `python scripts/create_full_db.py`.
- **AI**: `backend/services/ai_service.py` — NL→SQL через GPT-4o. Rate limit: 10 req/min/IP на `/api/chat`.
- **Pricing engine**: `backend/services/pricing_service.py` — 62 теста в `backend/tests/test_pricing_service.py`.

## Тесты

pytest.ini в `backend/`: `testpaths = tests`, паттерн `test_*.py`. Тесты используют in-memory SQLite (см. `backend/tests/conftest.py`).

```bash
cd backend && python -m pytest tests/ -v
cd backend && python -m pytest tests/test_pricing_service.py -v  # только pricing
```

## Ключевые границы

| Зона | Файлы | Владелец |
|------|-------|----------|
| API | `backend/routers/*.py` | backend-dev |
| Бизнес-логика | `backend/services/*.py` | backend-dev |
| UI | `frontend/src/components/*.tsx` | frontend-dev |
| Данные | `data/`, `scripts/`, `generate_data.py` | data-inzhener |
| Wiki | `wiki/` | wiki-maintainer (едственный писатель) |
| Агенты | `.claude/agents/*.md` | оркестратор |
| Дайджест | `rss_digest/` | digest-search |

## Правила

- **Wiki**: пишет только `wiki-maintainer`. Остальные только читают.
- **SQL**: только SELECT, без мутаций данных.
- **Отчёты**: в `reports/`, не в `knowledge/` или `data/`.
- **Таблицы**: при создании новой — полный цикл из 10 шагов (см. CLAUDE.md § "Полный цикл создания новой таблицы").
- **`.env`**: не коммитить. См. `.env.example` для шаблона.
- **`*.db`**: не коммитить (в `.gitignore`).

## Окружение

- Python 3.14+, Node.js 18+
- `OPENAI_API_KEY` обязателен для AI-чата
- `.env` в корне проекта (см. `.env.example`)
- MCP: Exa + Firecrawl (см. `.mcp.json`)

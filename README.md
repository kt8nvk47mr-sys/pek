# GenBI: Снабжение алюминиевого производства

Generative BI приложение для аналитики закупок каменноугольного пека (КУП) и нефтяного кокса — сырья для производства алюминия.

## Архитектура

```
┌──────────────────────────────────────────────────────────────────┐
│                       FRONTEND (React)                           │
│  Dashboard │ Chat AI │ Inventory │ Logistics │ Pricing           │
└──────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────┐
│                       BACKEND (FastAPI)                           │
│  REST API + NL→SQL AI-движок + Pricing Engine                    │
└──────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────┐
│                       DATABASE (SQLite)                           │
│  purchases, quality, suppliers, petroleum_coke, inventory,       │
│  logistics, contracts, market_prices, contract_pricing_formulas   │
└──────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────┐
│                 KNOWLEDGE BASE (Markdown)                         │
│  TECHNOLOGY, MATERIALS, QUALITY_STANDARDS, TERMINOLOGY            │
└──────────────────────────────────────────────────────────────────┘
```

## Быстрый старт

### 1. Установка зависимостей

```bash
# Backend
cd backend
pip install -r requirements.txt

# Frontend
cd frontend
npm install
```

### 2. Настройка окружения

```bash
# Создайте .env файл в корне проекта
cp .env.example .env

# Отредактируйте .env
OPENAI_API_KEY=sk-your-key-here
```

### 3. Генерация данных

```bash
python -m app.generate_data
```

### 4. Запуск

```bash
# Backend (порт 8000)
cd backend
uvicorn main:app --reload

# Frontend (порт 3000)
cd frontend
npm run dev
```

### 5. Откройте в браузере

- **Frontend:** http://localhost:3000
- **API Docs:** http://localhost:8000/docs

## Структура проекта

```
PEK/
├── README.md                    # Этот файл
├── .env.example                 # Шаблон переменных окружения
├── pitch_bi.db                  # SQLite база данных
│
├── backend/                     # FastAPI бэкенд
│   ├── main.py                  # Точка входа
│   ├── models.py                # Pydantic модели
│   ├── services/
│   │   ├── data_service.py      # CRUD и аналитика
│   │   ├── ai_service.py        # NL→SQL движок
│   │   └── pricing_service.py   # Pricing engine: формулы, расчёт, sensitivity
│   ├── routers/
│   │   ├── purchases.py         # Закупки КУП
│   │   ├── coke.py              # Нефтяной кокс
│   │   ├── quality.py           # Качество
│   │   ├── suppliers.py         # Поставщики
│   │   ├── inventory.py         # Остатки на складах
│   │   ├── logistics.py         # Трекинг поставок
│   │   ├── analytics.py         # Аналитика
│   │   ├── chat.py              # AI чат
│   │   └── pricing.py           # Ценообразование контрактов
│   ├── tests/
│   │   ├── conftest.py          # Фикстуры: in-memory DB, тестовые формулы
│   │   └── test_pricing_service.py  # 62 теста pricing engine
│   ├── pytest.ini               # Конфиг pytest
│   └── requirements.txt
│
├── frontend/                    # React фронтенд
│   ├── src/
│   │   ├── App.tsx              # Маршрутизация
│   │   ├── components/
│   │   │   ├── Layout.tsx       # Навигация
│   │   │   ├── Dashboard.tsx    # Дашборд с графиками
│   │   │   ├── Chat.tsx         # AI чат-аналитик
│   │   │   ├── Inventory.tsx    # Остатки на складах
│   │   │   ├── Logistics.tsx    # Трекинг поставок
│   │   │   └── Pricing.tsx      # Ценообразование: формулы, калькулятор, backtest
│   │   ├── api/client.ts        # API клиент
│   │   └── types/index.ts       # TypeScript типы
│   ├── package.json
│   └── vite.config.ts
│
├── knowledge/                   # База знаний для AI
│   ├── TECHNOLOGY.md            # Технология алюминия
│   ├── MATERIALS.md             # КУП и нефтяной кокс
│   ├── QUALITY_STANDARDS.md     # ТУ, ГОСТы
│   ├── BUSINESS_PROCESSES.md    # Процессы департамента
│   ├── TERMINOLOGY.md           # Глоссарий
│   ├── SQL_PATTERNS.md          # Типовые SQL-паттерны
│   ├── SUPPLIERS.md             # Обзор рынка
│   └── RISKS.md                 # Риски и compliance
│
└── data/
    ├── sample/                  # Sample данные (CSV)
    └── DATA_SPEC.md             # Спецификация данных
```

## Функциональность

### Dashboard
- KPI-карточки: объём, цена, брак
- Тренд цен на пек
- Сравнение с рыночными ценами
- Доля поставщиков по объёму
- Качество по поставщикам

### Chat AI
- Вопросы на естественном языке
- Автоматическая генерация SQL
- Таблицы и графики в ответе
- История запросов

### Inventory
- Остатки на складах по заводам
- Алерты о низком уровне safety stock
- Фильтры по типу материала

### Logistics
- Трекинг статуса поставок
- Отслеживание задержек
- Анализ причин задержек

### Pricing (Ценообразование)
- Формулы цен: fixed, floating (CPI/FX/сырьё), hybrid
- Калькулятор расчёта цены по формуле с breakdown по компонентам
- Sensitivity-анализ: влияние ±N% изменения параметра на цену (tornado-диаграмма)
- Backtest: сравнение расчётной цены с рыночными за N месяцев
- Сравнение контрактов: выбираешь 2+ контракта, видишь итоговую цену и компоненты
- Прогрессивная шкала объёмных скидок

## API Эндпоинты

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/api/kpi` | KPI метрики |
| GET | `/api/purchases/` | Список закупок (page, page_size) |
| GET | `/api/purchases/summary` | Агрегация закупок |
| GET | `/api/quality/` | Данные качества |
| GET | `/api/suppliers/` | Поставщики |
| GET | `/api/suppliers/comparison` | Сравнение поставщиков |
| GET | `/api/coke/` | Закупки кокса (page, page_size) |
| GET | `/api/coke/summary` | Агрегация кокса |
| GET | `/api/inventory/` | Остатки на складах (page, page_size, material_type) |
| GET | `/api/logistics/` | Трекинг поставок (page, page_size, status) |
| GET | `/api/export/{table}` | Экспорт таблицы в CSV/XLSX |
| GET | `/api/analytics/price-trend` | Тренд цен |
| GET | `/api/analytics/market-comparison` | Сравнение с рынком |
| POST | `/api/chat/` | AI чат (NL→SQL) |
| GET | `/api/pricing/formulas` | Список формул ценообразования |
| GET | `/api/pricing/formulas/{id}` | Детали формулы |
| POST | `/api/pricing/calculate` | Расчёт цены по формуле |
| POST | `/api/pricing/sensitivity` | Sensitivity-анализ |
| POST | `/api/pricing/backtest` | Backtest формулы vs рынок |
| POST | `/api/pricing/compare` | Сравнение контрактов |
| GET | `/api/pricing/volume-discount/{id}` | Анализ объёмных скидок |

## Тесты

```bash
cd backend
python -m pytest tests/ -v
```

62 теста покрывают pricing engine:
- Расчёт цен (fixed/floating/hybrid), все компоненты
- Индексация (CPI, FX, commodity)
- Sensitivity-анализ
- Backtest vs рыночные цены
- Сравнение контрактов
- Анализ объёмных скидок
- Edge cases (нулевой объём, деление на 0, округление)

## Технологии

| Компонент | Технология |
|-----------|------------|
| Backend | FastAPI + Python 3.14+ |
| Database | SQLite |
| AI | OpenAI GPT-4o |
| Frontend | React 18 + TypeScript |
| UI | Tailwind CSS |
| Charts | Recharts |
| Build | Vite |
| Tests | pytest |

## Лицензия

MIT

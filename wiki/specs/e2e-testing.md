---
title: "E2E тестирование: Playwright"
type: spec
created: 2026-07-20
updated: 2026-07-20
sources:
  - frontend/src/
  - backend/tests/
tags: [e2e, testing, playwright, automation]
---

# E2E тестирование: Playwright

## Проблема

Сейчас есть:
- Backend: 186+ pytest тестов (unit + integration)
- Frontend: 0 E2E тестов

Нет проверки критичных пользовательских сценариев:
- Работает ли chat после деплоя?
- Отображается ли дашборд?
- Работает ли pricing calculator?
- Экспортируются ли данные?

## Решение

Playwright E2E тесты для критичных flows.

## Стек

| Компонент | Технология |
|-----------|-----------|
| Framework | Playwright |
| Language | TypeScript |
| Runner | @playwright/test |
| Browser | Chromium (primary), Firefox, WebKit |

## Структура

```
frontend/tests/e2e/
├── dashboard.spec.ts     # KPI, графики, навигация
├── chat.spec.ts          # AI чат, SQL, auto-chart
├── pricing.spec.ts       # Формулы, калькулятор, backtest
├── inventory.spec.ts     # Таблица, фильтры, пагинация
├── logistics.spec.ts     # Трекинг, статусы
├── export.spec.ts        # CSV/XLSX экспорт
├── auth.spec.ts          # (будущее) Логин, роли
└── fixtures/
    └── test-data.ts      # Тестовые данные
```

## Критичные сценарии

### Dashboard
- [ ] KPI-карточки отображаются
- [ ] Графики рендерятся
- [ ] Навигация работает

### Chat
- [ ] Отправка вопроса
- [ ] Получение SQL-ответа
- [ ] Отображение таблицы/графика
- [ ] Quick questions работают

### Pricing
- [ ] Список формул загружается
- [ ] Калькулятор считает цену
- [ ] Sensitivity анализ работает
- [ ] Backtest запускается
- [ ] Сравнение контрактов работает

### Inventory
- [ ] Таблица загружается
- [ ] Фильтры работают
- [ ] Пагинация работает
- [ ] Экспорт работает

## Конфигурация

```typescript
// playwright.config.ts
import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './tests/e2e',
  timeout: 30000,
  retries: 1,
  use: {
    baseURL: 'http://localhost:3000',
    screenshot: 'only-on-failure',
    trace: 'retain-on-failure',
  },
  projects: [
    { name: 'chromium', use: { browserName: 'chromium' } },
  ],
  webServer: {
    command: 'npm run dev',
    port: 3000,
    reuseExistingServer: true,
  },
});
```

## CI/CD интеграция

```yaml
# .github/workflows/e2e.yml
- name: Run E2E tests
  run: npx playwright test
  env:
    CI: true
```

## Покрытие

| Область | Приоритет | Покрытие |
|---------|-----------|----------|
| Dashboard | High | KPI, графики, навигация |
| Chat | High | Полный flow вопрос→ответ |
| Pricing | High | Все 4 подвкладки |
| Inventory | Medium | Таблица, фильтры |
| Logistics | Medium | Трекинг, статусы |
| Export | Low | CSV/XLSX |

## Связанные страницы

- [[code/frontend-overview]]
- [[code/backend-overview]]

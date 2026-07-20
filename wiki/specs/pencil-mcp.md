---
title: Pencil MCP — UI-прототипирование
type: spec
created: 2026-07-17
updated: 2026-07-17
sources:
  - https://pencil.dev
  - https://www.npmjs.com/package/@pencil.dev/cli
tags: [pencil, mcp, ui, prototyping, design]
---

# Pencil MCP — UI-прототипирование

## Что это

Pencil — векторный инструмент проектирования, интегрированный в VS Code. Через MCP-протокол агенты могут программно создавать и редактировать UI-прототипы в формате `.pen`.

- **Расширение VS Code:** `highagency.pencildev` (High Agency, Inc.)
- **CLI:** `@pencil.dev/cli` v0.2.8 (npm)
- **Сайт:** https://pencil.dev

## Установка

```bash
npm install -g @pencil.dev/cli
pencil login                        # интерактивная авторизация
pencil status                       # проверка статуса
```

### Авторизация

| Метод | Команда | Где хранится |
|-------|---------|--------------|
| Интерактивная | `pencil login` | `~/.pencil/session-cli.json` |
| Non-interactive | `pencil login --email user@example.com --code 123456` | то же |
| CLI key (CI/CD) | `PENCIL_CLI_KEY=pencil_cli_...` (env) | не хранится |

CLI key — приоритетнее session token. Создаётся в настройках организации на pencil.dev.

## Режимы работы

### App mode (VS Code)

Подключение к запущенному расширению Pencil в VS Code. Изменения отображаются на холсте в реальном времени.

```bash
pencil interactive -a vscode -i design.pen
```

### Headless mode

Без GUI. Работает локально, результат сохраняется через `save()`.

```bash
pencil interactive -o output.pen
pencil interactive -i input.pen -o output.pen
```

### AI-агент (CLI)

Запуск AI-агента для генерации designs по промпту:

```bash
pencil --out design.pen --prompt "Создай login page" --agent claude
pencil --in existing.pen --out modified.pen --prompt "Добавь sidebar" --agent claude
```

Агенты: `claude`, `codex`, `gemini`. Модель задаётся через `--model`.

## MCP-инструменты

### Design Operations

| Инструмент | Описание |
|------------|----------|
| `batch_design` | Insert, Update, Delete, Move, Copy, Replace, SetVariables, Generate, FindEmptySpace |
| `batch_get` | Поиск и чтение нод по паттерну или ID |
| `get_variables` | Чтение design-переменных |
| `get_editor_state` | Метаданные и структура документа (включая схему) |
| `snapshot_layout` | Структура документа с computed bounds |

### Visual Operations

| Инструмент | Описание |
|------------|----------|
| `get_screenshot` | Рендер ноды в PNG (headless через CanvasKit) |
| `export_nodes` | Экспорт нод в PNG/JPEG/WEBP/PDF |

### Guidelines

| Инструмент | Описание |
|------------|----------|
| `get_guidelines` | Загрузка гайдов и стилей для .pen файлов |

### Image Generation (через batch_design)

| Операция | Описание |
|----------|----------|
| `G(nodeId, "ai", prompt)` | AI-генерация изображения по текстовому промпту |
| `G(nodeId, "stock", keywords)` | Стоковое фото из Unsplash |

## Примеры использования

### Создание нового design

```bash
pencil --out login.pen --prompt "Создай login page с email/password полями и кнопкой Sign In" --agent claude
```

### Модификация существующего

```bash
pencil --in dashboard.pen --out dashboard-v2.pen --prompt "Добавь sidebar с навигацией" --agent claude
```

### Batch-обработка

```json
{
  "tasks": [
    { "out": "landing.pen", "prompt": "SaaS landing page с hero, features, pricing" },
    { "in": "existing.pen", "out": "v2.pen", "prompt": "Добавь dark mode toggle" },
    { "out": "mobile.pen", "model": "claude-haiku-4-5", "prompt": "Mobile hamburger menu" }
  ]
}
```

```bash
pencil --tasks batch-tasks.json --agent claude
```

### Interactive shell (пример сессии)

```
pencil > get_editor_state({ include_schema: true })
pencil > get_guidelines()
pencil > batch_design({ input: 'rect=Insert(document,{type:"rectangle",name:"Foo",x:10,y:10,width:300,height:200,fill:"#E5484D"})' })
pencil > get_screenshot({ nodeId: "hero" })
pencil > save()
pencil > exit()
```

## Экспорт

```bash
pencil --in design.pen --export result.png --export-scale 2
pencil --in design.pen --export result.pdf --export-type pdf
```

Форматы: `png`, `jpeg`, `webp`, `pdf`. Scale factor: `--export-scale`.

## Ограничения CLI vs Desktop

- Нет real-time превью в headless mode
- Нет интерактивного UI (selection, zoom, pan)
- Нет browsing библиотек (.pen libraries)

## Окружение

| Переменная | Описание |
|------------|----------|
| `PENCIL_CLI_KEY` | CLI API key для CI/CD |
| `PENCIL_AGENT_API_KEY` | API key агента |
| `ANTHROPIC_API_KEY` | Anthropic key для Claude агентов |
| `PENCIL_API_BASE` | Backend URL (default: `https://api.pencil.dev`) |

## Интеграция с GenBI

### Использование из frontend-dev агента

1. Установить `@pencil.dev/cli` глобально
2. Авторизоваться через `pencil login`
3. Использовать `pencil --out <file> --prompt "<описание>" --agent claude` для генерации прототипов
4. Или `pencil interactive -a vscode` для работы через VS Code

### Паттерн: design → code

1. Сгенерировать прототип в Pencil (`batch_design`)
2. Экспортировать скриншоты для визуальной проверки (`get_screenshot`)
3. Реализовать компоненты в React/TypeScript поdesignу

### Связь с wiki

- Дизайн-решения фиксируются в `wiki/domains/` или `wiki/code/`
- Скриншоты prototypов хранятся рядом с компонентами (git)

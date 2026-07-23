---
title: "Docker и деплой"
type: spec
created: 2026-07-20
updated: 2026-07-20
sources:
  - backend/
  - frontend/
tags: [docker, deployment, devops, containerization]
---

# Docker и деплой

## Проблема

Сейчас запуск проекта требует:
1. Установить Python 3.14+, Node.js 18+
2. `pip install -r requirements.txt`
3. `npm install`
4. Настроить `.env`
5. `python scripts/create_full_db.py`
6. Запустить backend и frontend отдельно

Это хрупко, зависит от окружения, сложно для новичков.

## Решение

Docker + docker-compose для запуска одной командой.

## Архитектура

```
docker-compose.yml
├── backend (FastAPI + Uvicorn)
│   ├── Dockerfile
│   └── .env
├── frontend (Vite dev / Nginx prod)
│   ├── Dockerfile
│   └── nginx.conf
└── database (SQLite volume)
```

## Dockerfile

### Backend

```dockerfile
FROM python:3.14-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
```

### Frontend

```dockerfile
FROM node:18-alpine

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .

EXPOSE 3000

CMD ["npm", "run", "dev"]
```

## docker-compose.yml

```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    volumes:
      - ./backend:/app
      - ./data:/app/data
      - db-data:/app/data
    env_file:
      - .env
    depends_on:
      - db

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    volumes:
      - ./frontend:/app
      - /app/node_modules
    depends_on:
      - backend

  db:
    image: sqlite:latest
    volumes:
      - db-data:/data

volumes:
  db-data:
```

## Makefile

```makefile
.PHONY: dev stop clean logs

dev:
	docker-compose up --build

stop:
	docker-compose down

clean:
	docker-compose down -v
	docker system prune

logs:
	docker-compose logs -f
```

## Среды

| Среда | Описание | Порт |
|-------|----------|------|
| development | `docker-compose up` | 3000, 8000 |
| production | `docker-compose -f docker-compose.prod.yml up` | 80, 443 |

## CI/CD

```yaml
# .github/workflows/docker.yml
- name: Build and push
  run: |
    docker-compose build
    docker-compose up -d
    docker-compose run backend pytest
```

## Связанные страницы

- [[code/backend-overview]]
- [[code/frontend-overview]]

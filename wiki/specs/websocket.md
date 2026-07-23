---
title: "WebSocket: Real-time уведомления"
type: spec
created: 2026-07-20
updated: 2026-07-20
sources:
  - backend/main.py
  - frontend/src/
tags: [websocket, realtime, notifications, live]
---

# WebSocket: Real-time уведомления

## Проблема

Сейчас все обновления данных происходят через polling (каждые N секунд). Это:
- Расходует лишние ресурсы (лишние HTTP-запросы)
- Задержка обновлений до N секунд
- Нет push-уведомлений для критичных событий

## Решение

WebSocket для live-обновлений KPI, алертов, статусов поставок.

## Архитектура

```
Frontend (WebSocket) ←→ Backend (FastAPI WebSocket) ←→ Services
                              ↓
                         Event Bus (in-memory)
                              ↓
                         Broadcast to all clients
```

## Каналы

| Канал | Описание | Частота |
|-------|----------|---------|
| `kpi` | Обновление KPI-метрик | При изменении данных |
| `alerts` | Новые алерты | Real-time |
| `logistics` | Изменение статуса поставок | При изменении |
| `chat` | Streaming AI-ответов | SSE (уже реализовано) |

## Backend

### WebSocket Endpoint

```python
@app.websocket("/ws/{channel}")
async def websocket_endpoint(websocket: WebSocket, channel: str):
    await websocket.accept()
    # Subscribe to channel
    # Broadcast events
    # Handle disconnect
```

### Event Bus

```python
class EventBus:
    def __init__(self):
        self.subscribers: dict[str, list[WebSocket]] = {}
    
    async def publish(self, channel: str, data: dict):
        for ws in self.subscribers.get(channel, []):
            await ws.send_json(data)
    
    def subscribe(self, channel: str, ws: WebSocket):
        self.subscribers.setdefault(channel, []).append(ws)
    
    def unsubscribe(self, channel: str, ws: WebSocket):
        self.subscribers[channel].remove(ws)
```

### Интеграция с сервисами

- `alerts_service.py`: при создании алерта → `event_bus.publish("alerts", alert)`
- `data_service.py`: при обновлении данных → `event_bus.publish("kpi", metrics)`
- `logistics.py`: при изменении статуса → `event_bus.publish("logistics", status)`

## Frontend

### WebSocket Hook

```typescript
function useWebSocket(channel: string) {
  const [data, setData] = useState(null);
  
  useEffect(() => {
    const ws = new WebSocket(`ws://localhost:8000/ws/${channel}`);
    ws.onmessage = (event) => setData(JSON.parse(event.data));
    return () => ws.close();
  }, [channel]);
  
  return data;
}
```

### Интеграция с компонентами

- `Dashboard.tsx`: KPI обновляются через WebSocket
- `AlertsPanel.tsx`: Новые алерты появляются real-time
- `Logistics.tsx`: Статусы поставок обновляются live

## Тестирование

- Unit тесты для EventBus
- Integration тесты для WebSocket endpoints
- E2E тесты для live-обновлений

## Связанные страницы

- [[code/backend-overview]]
- [[code/frontend-overview]]
- [[specs/nl-to-sql]] (SSE streaming)

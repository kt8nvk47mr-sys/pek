"""WebSocket support for real-time updates."""
import asyncio
import json
import logging
from typing import Any
from fastapi import WebSocket, WebSocketDisconnect

logger = logging.getLogger("genbi.websocket")


class EventBus:
    """In-memory event bus for broadcasting to WebSocket clients."""

    def __init__(self):
        self._subscribers: dict[str, list[WebSocket]] = {}

    async def publish(self, channel: str, data: dict[str, Any]):
        """Publish event to all subscribers of a channel."""
        if channel not in self._subscribers:
            return
        dead: list[WebSocket] = []
        for ws in self._subscribers[channel]:
            try:
                await ws.send_json(data)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self._subscribers[channel].remove(ws)

    def subscribe(self, channel: str, ws: WebSocket):
        """Subscribe a WebSocket to a channel."""
        self._subscribers.setdefault(channel, []).append(ws)
        logger.info("Client subscribed to %s (total: %d)", channel, len(self._subscribers[channel]))

    def unsubscribe(self, channel: str, ws: WebSocket):
        """Unsubscribe a WebSocket from a channel."""
        if channel in self._subscribers and ws in self._subscribers[channel]:
            self._subscribers[channel].remove(ws)
            logger.info("Client unsubscribed from %s (total: %d)", channel, len(self._subscribers[channel]))

    @property
    def channels(self) -> dict[str, int]:
        """Return channel subscriber counts."""
        return {ch: len(subs) for ch, subs in self._subscribers.items()}


# Global event bus instance
event_bus = EventBus()

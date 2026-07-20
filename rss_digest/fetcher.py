"""
Загрузка RSS-лент и API с кэшированием в SQLite и retry.
"""

import hashlib
import logging
import sqlite3
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

import feedparser
import requests

log = logging.getLogger(__name__)


class FetchCache:
    """Кэш результатов в SQLite (TTL = 24ч)."""

    def __init__(self, db_path: str = "digest_cache.db"):
        self.conn = sqlite3.connect(db_path)
        self._ensure_table()

    def _ensure_table(self):
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS cache (
                key    TEXT PRIMARY KEY,
                data   TEXT NOT NULL,
                ts     REAL NOT NULL
            )
            """
        )
        self.conn.commit()

    def get(self, key: str, ttl_hours: int = 24) -> Optional[str]:
        row = self.conn.execute(
            "SELECT data, ts FROM cache WHERE key = ?", (key,)
        ).fetchone()
        if row is None:
            return None
        data, ts = row
        if time.time() - ts > ttl_hours * 3600:
            return None
        return data

    def set(self, key: str, data: str):
        self.conn.execute(
            "INSERT OR REPLACE INTO cache (key, data, ts) VALUES (?, ?, ?)",
            (key, data, time.time()),
        )
        self.conn.commit()

    def close(self):
        self.conn.close()


def _cache_key(url: str) -> str:
    return hashlib.sha256(url.encode()).hexdigest()[:16]


def fetch_feed(
    url: str,
    cache: FetchCache,
    retries: int = 2,
    backoff: float = 1.5,
    timeout: int = 10,
) -> list[dict]:
    """
    Загружает RSS-ленту по URL.
    Возвращает список словарей: {title, link, published, summary, source_url}.
    """
    cache_key = _cache_key(url)
    cached = cache.get(cache_key)
    if cached is not None:
        return _parse_cached_items(cached)

    text = None
    for attempt in range(retries):
        try:
            resp = requests.get(url, timeout=timeout, headers={
                "User-Agent": "RSS-Digest/1.0 (internal)"
            })
            resp.raise_for_status()
            text = resp.text
            break
        except requests.RequestException as e:
            log.warning("Attempt %d/%d failed for %s: %s", attempt + 1, retries, url, e)
            if attempt < retries - 1:
                time.sleep(backoff ** (attempt + 1))

    if text is None:
        log.error("All retries exhausted for %s", url)
        return []

    cache.set(cache_key, text)
    return _parse_feed_items(text, url)


def _parse_feed_items(text: str, source_url: str) -> list[dict]:
    feed = feedparser.parse(text)
    items = []
    for entry in feed.entries[:30]:
        items.append({
            "title": entry.get("title", "").strip(),
            "link": entry.get("link", ""),
            "published": entry.get("published", entry.get("updated", "")),
            "summary": _clean_summary(entry.get("summary", "")),
            "source_url": source_url,
        })
    return items


def _parse_cached_items(text: str) -> list[dict]:
    return _parse_feed_items(text, "")


def _clean_summary(raw: str) -> str:
    """Убирает HTML-теги из summary."""
    import re
    clean = re.sub(r"<[^>]+>", "", raw)
    return clean.strip()[:300]

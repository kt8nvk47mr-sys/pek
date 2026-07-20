"""
Модуль анализа сайтов через Firecrawl.
Заменяет Playwright для скрейпинга сайтов без RSS-лент.
"""

import json
import logging
import subprocess
from typing import Optional
from urllib.parse import urljoin

log = logging.getLogger(__name__)


def firecrawl_scrape(url: str, formats: list[str] = None) -> Optional[dict]:
    """
    Извлекает контент со страницы через Firecrawl.

    Args:
        url: URL страницы
        formats: Форматы вывода (markdown, html, rawHtml)

    Returns:
        dict — {url, title, markdown, metadata} или None при ошибке
    """
    if formats is None:
        formats = ["markdown"]

    try:
        mcp_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "firecrawl_scrape",
                "arguments": {
                    "url": url,
                    "formats": formats,
                    "onlyMainContent": True,
                }
            }
        }

        result = subprocess.run(
            ["npx", "-y", "firecrawl-mcp"],
            input=json.dumps(mcp_request) + "\n",
            capture_output=True,
            text=True,
            timeout=30,
        )

        if result.returncode != 0:
            log.error("Firecrawl scrape failed for %s: %s", url, result.stderr)
            return None

        response = json.loads(result.stdout)
        if "result" in response and "content" in response["result"]:
            content = response["result"]["content"]
            if isinstance(content, list) and len(content) > 0:
                data = json.loads(content[0].get("text", "{}"))
                return _parse_firecrawl_response(url, data)

        return None

    except Exception as e:
        log.error("Firecrawl scrape error for %s: %s", url, e)
        return None


def _parse_firecrawl_response(url: str, data: dict) -> Optional[dict]:
    """Парсит ответ Firecrawl scrape."""
    try:
        return {
            "url": url,
            "title": data.get("metadata", {}).get("title", ""),
            "markdown": data.get("markdown", ""),
            "metadata": {
                "description": data.get("metadata", {}).get("description", ""),
                "language": data.get("metadata", {}).get("language", ""),
                "sourceURL": data.get("metadata", {}).get("sourceURL", url),
            }
        }
    except Exception as e:
        log.error("Failed to parse firecrawl response: %s", e)
        return None


def scrape_site(config: dict) -> list[dict]:
    """
    Скрейпит сайт через Firecrawl (замена Playwright).

    Args:
        config: dict с полями:
            url: str — URL для скрейпинга
            name: str — название источника
            selectors: dict — не используется (Firecrawl сам определяет контент)
            max_items: int — максимум статей

    Returns:
        list[dict] — статьи {title, link, summary, published}
    """
    url = config["url"]
    name = config.get("name", url)
    max_items = config.get("max_items", 15)

    log.info("Firecrawl скрейпинг: %s (%s)", name, url)

    # Пытаемся извлечь контент
    result = firecrawl_scrape(url)
    if not result:
        log.error("  Не удалось извлечь контент с %s", url)
        return []

    # Парсим Markdown в список статей
    items = _extract_items_from_markdown(result["markdown"], url)

    log.info("  → %d статей извлечено", len(items))
    return items[:max_items]


def _extract_items_from_markdown(markdown: str, base_url: str) -> list[dict]:
    """Извлекает статьи из Markdown-контента."""
    import re

    items = []
    seen_urls = set()

    # Ищем ссылки в формате [текст](url)
    link_pattern = r'\[([^\]]+)\]\(([^)]+)\)'
    for match in re.finditer(link_pattern, markdown):
        title = match.group(1).strip()
        link = match.group(2).strip()

        # Пропускаем навигационные ссылки
        if len(title) < 15 or len(title) > 300:
            continue
        skip_texts = ['Читать подробнее', 'Показать еще', 'Подробнее', 'Read more']
        if any(s in title for s in skip_texts):
            continue

        # Нормализуем URL
        if not link.startswith('http'):
            link = urljoin(base_url, link)

        if link in seen_urls:
            continue
        seen_urls.add(link)

        items.append({
            "title": title,
            "link": link,
            "summary": "",
            "published": "",
        })

    # Если ссылок нет, пробуем извлечь заголовки
    if not items:
        heading_pattern = r'^#{1,3}\s+(.+)$'
        for match in re.finditer(heading_pattern, markdown, re.MULTILINE):
            title = match.group(1).strip()
            if len(title) > 10:
                items.append({
                    "title": title,
                    "link": base_url,
                    "summary": "",
                    "published": "",
                })

    return items

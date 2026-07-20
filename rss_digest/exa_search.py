"""
Модуль поиска новостей через Exa Search.
Заменяет RSS-ленты для поиска свежих новостей об алюминиевой отрасли.
"""

import json
import logging
import subprocess
from datetime import datetime, timedelta
from typing import Optional

log = logging.getLogger(__name__)


def exa_search(query: str, num_results: int = 10, search_type: str = "neural") -> list[dict]:
    """
    Выполняет поиск через Exa MCP сервер.

    Args:
        query: Поисковый запрос
        num_results: Количество результатов
        search_type: Тип поиска (neural | keyword)

    Returns:
        list[dict] — список статей {title, url, published, summary, score}
    """
    try:
        # Формируем MCP-запрос
        mcp_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "exa_search",
                "arguments": {
                    "query": query,
                    "numResults": num_results,
                    "type": search_type,
                    "startPublishedDate": (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d"),
                    "endPublishedDate": datetime.now().strftime("%Y-%m-%d"),
                }
            }
        }

        # Вызываем exa-mcp-server через subprocess
        result = subprocess.run(
            ["npx", "-y", "exa-mcp-server"],
            input=json.dumps(mcp_request) + "\n",
            capture_output=True,
            text=True,
            timeout=30,
        )

        if result.returncode != 0:
            log.error("Exa search failed: %s", result.stderr)
            return []

        # Парсим ответ
        response = json.loads(result.stdout)
        if "result" in response and "content" in response["result"]:
            content = response["result"]["content"]
            if isinstance(content, list) and len(content) > 0:
                data = json.loads(content[0].get("text", "{}"))
                return _parse_exa_results(data)

        return []

    except Exception as e:
        log.error("Exa search error: %s", e)
        return []


def _parse_exa_results(data: dict) -> list[dict]:
    """Парсит результаты Exa Search в стандартный формат."""
    results = []
    for item in data.get("results", []):
        results.append({
            "title": item.get("title", "").strip(),
            "link": item.get("url", ""),
            "published": item.get("publishedDate", ""),
            "summary": _clean_summary(item.get("text", "")),
            "source": item.get("author", ""),
            "relevance_score": item.get("score", 0),
        })
    return results


def _clean_summary(raw: str) -> str:
    """Очищает текст от лишних символов."""
    import re
    clean = re.sub(r"<[^>]+>", "", raw)
    return clean.strip()[:500]


def search_aluminum_news(topics: list[str] | None = None) -> dict[str, list[dict]]:
    """
    Ищет новости по всем темам дайджеста.

    Args:
        topics: Список тем для поиска. Если None — все темы.

    Returns:
        dict[str, list[dict]] — новости, сгруппированные по темам
    """
    from .sources import TOPIC_ORDER

    if topics is None:
        topics = TOPIC_ORDER

    # Поисковые запросы по темам
    queries = {
        "prices": [
            "алюминий цена LME сегодня",
            "aluminum price forecast 2026",
            "alumina price latest",
        ],
        "competitors": [
            "RUSAL новости производство",
            "Rio Tinto aluminum news",
            "Glencore aluminum production",
        ],
        "regulatory": [
            "алюминий пошлины экспорт",
            "aluminum sanctions 2026",
            "carbon border tax aluminum",
        ],
        "tech": [
            "алюминий технологии переработка",
            "aluminum smelting innovation",
            "anode production technology",
        ],
        "macro": [
            "алюминий рынок прогноз",
            "aluminum market outlook 2026",
            "aluminum supply demand forecast",
        ],
    }

    all_news = {}
    for topic in topics:
        topic_queries = queries.get(topic, [])
        topic_articles = []

        for q in topic_queries:
            articles = exa_search(q, num_results=5)
            topic_articles.extend(articles)

        # Дедупликация по URL
        seen_urls = set()
        unique_articles = []
        for article in topic_articles:
            url = article.get("link", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique_articles.append(article)

        all_news[topic] = unique_articles

    return all_news

"""Digest router: алюминиевый дайджест новостей."""
import importlib.util
import sys
from pathlib import Path
from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse

from ..routers.auth import current_user_if_required

# Add rss_digest to sys.path for imports (using importlib-style path setup)
_rss_path = str(Path(__file__).parent.parent.parent / "rss_digest")
if _rss_path not in sys.path:
    sys.path.insert(0, _rss_path)

router = APIRouter(dependencies=[Depends(current_user_if_required)])


@router.get("/generate")
def generate_digest():
    """Генерирует дайджест и возвращает данные."""
    from rss_digest.main import load_config, collect_items
    from rss_digest.formatter import build_html
    from rss_digest.quotes import get_market_data
    from rss_digest.sources import TOPIC_LABELS, TOPIC_ORDER

    cfg = load_config()
    market = get_market_data()
    grouped = collect_items(cfg)
    html = build_html(grouped, TOPIC_LABELS, TOPIC_ORDER, market_data=market)

    total = sum(len(v) for v in grouped.values())
    return {
        "html": html,
        "total": total,
        "topics": {k: len(v) for k, v in grouped.items()},
        "market": market,
    }


@router.get("/view", response_class=HTMLResponse)
def view_digest():
    """Возвращает HTML-дайджест для отображения в iframe."""
    from rss_digest.main import load_config, collect_items
    from rss_digest.formatter import build_html
    from rss_digest.quotes import get_market_data
    from rss_digest.sources import TOPIC_LABELS, TOPIC_ORDER

    cfg = load_config()
    market = get_market_data()
    grouped = collect_items(cfg)
    html = build_html(grouped, TOPIC_LABELS, TOPIC_ORDER, market_data=market)
    return HTMLResponse(content=html)


@router.get("/market")
def get_market():
    """Только рыночные данные для дайджеста."""
    from rss_digest.quotes import get_market_data
    return get_market_data()


@router.get("/news")
def get_news(topics: str | None = None):
    """Новости, сгруппированные по темам."""
    from rss_digest.main import load_config, collect_items
    from rss_digest.sources import TOPIC_LABELS, TOPIC_ORDER

    cfg = load_config()
    grouped = collect_items(cfg)

    result = {}
    for topic in TOPIC_ORDER:
        if topics and topic not in topics.split(","):
            continue
        items = grouped.get(topic, [])
        result[topic] = {
            "label": TOPIC_LABELS[topic],
            "items": [
                {
                    "title": i.get("title", ""),
                    "link": i.get("link", ""),
                    "source": i.get("source", ""),
                    "summary": i.get("summary", ""),
                    "published": i.get("published", ""),
                    "score": i.get("relevance_score", 0),
                }
                for i in items
            ],
        }

    return {"topics": result, "total": sum(len(v["items"]) for v in result.values())}


@router.get("/keywords")
def get_keywords():
    """Извлекает ключевые слова из заголовков новостей для word cloud."""
    import re
    from collections import Counter
    from rss_digest.main import load_config, collect_items

    cfg = load_config()
    grouped = collect_items(cfg)

    # Стоп-слова
    stop = set("и в на не с по к о а что это как из за для от но ли же бы ни у то все так его she".split())
    words = Counter()
    for items in grouped.values():
        for item in items:
            title = item.get("title", "")
            for w in re.findall(r"[а-яА-ЯёЁa-zA-Z]{3,}", title):
                wl = w.lower()
                if wl not in stop:
                    words[wl] += 1

    top = words.most_common(40)
    if not top:
        return {"words": []}
    max_count = top[0][1]
    return {
        "words": [
            {"text": w, "count": c, "weight": round(c / max_count, 2)}
            for w, c in top
        ]
    }

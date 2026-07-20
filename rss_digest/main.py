"""
RSS Digest — точка входа.

Собирает новости из RSS-каналов, классифицирует по темам,
формирует HTML-дайджест и отправляет по почте.

Использование:
    python main.py              # ручной запуск
    python main.py --dry-run    # без отправки, сохраняет digest.html
    python main.py --cron       # автоматический режим (логи в stderr)
"""

import argparse
import logging
import sys
from datetime import datetime, timedelta
from pathlib import Path

import yaml

from .classifier import classify_item, deduplicate
from .exa_search import search_aluminum_news
from .fetcher import FetchCache, fetch_feed
from .firecrawl_client import scrape_site as firecrawl_scrape_site
from .formatter import build_html
from .quotes import get_market_data
from .scraper import scrape_all, close_browser, _parse_date
from .sender import send_email
from .sources import SOURCES, TOPIC_LABELS, TOPIC_ORDER

BASE_DIR = Path(__file__).parent


def load_config(path: str = "config.yaml") -> dict:
    cfg_path = BASE_DIR / path
    with open(cfg_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def setup_logging(log_file: str | None = None, cron: bool = False):
    handlers = []
    if cron:
        handlers.append(logging.StreamHandler(sys.stderr))
    else:
        handlers.append(logging.StreamHandler(sys.stdout))

    if log_file:
        # Делаем путь абсолютным относительно rss_digest, если он относительный
        if not Path(log_file).is_absolute():
            log_file = str(BASE_DIR / log_file)
        handlers.append(logging.FileHandler(log_file, encoding="utf-8"))

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=handlers,
    )



def collect_items(cfg: dict, verbose: bool = False) -> dict[str, list[dict]]:
    cache_db = cfg.get("cache_db", "digest_cache.db")
    # Делаем путь абсолютным относительно rss_digest, если он относительный
    if not Path(cache_db).is_absolute():
        cache_db = str(BASE_DIR / cache_db)
    cache = FetchCache(cache_db)
    grouped: dict[str, list[dict]] = {t: [] for t in TOPIC_ORDER}
    log = logging.getLogger(__name__)

    all_items = []
    total_fetched = 0
    max_age_days = cfg.get("max_age_days", 7)
    cutoff = datetime.now() - timedelta(days=max_age_days)

    # ── RSS-ленты ──
    for source in SOURCES:
        url = source["url"]
        topic = source["topic"]
        name = source.get("name", url)
        strict = source.get("strict", False)
        log.info("Загрузка: %s%s", name, " [strict]" if strict else "")
        try:
            items = fetch_feed(url, cache, retries=2)
        except Exception as e:
            log.error("Ошибка загрузки %s: %s", name, e)
            continue

        total_fetched += len(items)
        passed = 0
        for item in items:
            item["source"] = name
            item["topic_hint"] = topic

            # Фильтрация по дате
            pub_date = _parse_date(item.get("published", ""))
            if pub_date:
                # Убираем таймзону для сравнения
                if pub_date.tzinfo:
                    pub_date = pub_date.replace(tzinfo=None)
                if pub_date < cutoff:
                    continue

            topic_key, score, reason = classify_item(item, cfg, strict=strict)
            if topic_key:
                item["topic"] = topic_key
                item["relevance_score"] = score
                all_items.append(item)
                passed += 1
            elif verbose:
                log.info(
                    "  → отфильтровано: %s [%s]",
                    item.get("title", "")[:50],
                    reason,
                )

        if verbose:
            log.info("  → %d/%d прошли фильтр", passed, len(items))

    cache.close()

    # ── Скрейпинг (Playwright — fallback) ──
    scraper_sources = cfg.get("scraper_sources", [])
    use_firecrawl = cfg.get("use_firecrawl", True)
    use_exa = cfg.get("use_exa", True)

    if scraper_sources:
        if use_firecrawl:
            log.info("Скрейпинг сайтов через Firecrawl (%d источников)...", len(scraper_sources))
            for src in scraper_sources:
                items = firecrawl_scrape_site(src)
                name = src.get("name", src.get("url", ""))
                topic = src.get("topic", "macro")
                for item in items:
                    item["source"] = name
                    item["topic_hint"] = topic
                    topic_key, score, reason = classify_item(item, cfg, strict=False)
                    if topic_key:
                        item["topic"] = topic_key
                        item["relevance_score"] = score
                        all_items.append(item)
        else:
            log.info("Скрейпинг сайтов через Playwright (%d источников)...", len(scraper_sources))
            scraped = scrape_all(scraper_sources, max_age_days=max_age_days)
            total_fetched += len(scraped)
            passed = 0
            for item in scraped:
                name = item.get("source", "scraper")
                strict = False  # скрейперы — отраслевые, strict не нужен
                topic_key, score, reason = classify_item(item, cfg, strict=strict)
                if topic_key:
                    item["topic"] = topic_key
                    item["relevance_score"] = score
                    all_items.append(item)
                    passed += 1
                elif verbose:
                    log.info(
                        "  → отфильтровано: %s [%s]",
                        item.get("title", "")[:50],
                        reason,
                    )
            if verbose:
                log.info("  → скрейпинг: %d/%d прошли фильтр", passed, len(scraped))

    # ── Exa Search (поиск новостей) ──
    if use_exa:
        log.info("Поиск новостей через Exa Search...")
        exa_news = search_aluminum_news()
        for topic, articles in exa_news.items():
            for item in articles:
                item["source"] = "Exa Search"
                item["topic_hint"] = topic
                topic_key, score, reason = classify_item(item, cfg, strict=False)
                if topic_key:
                    item["topic"] = topic_key
                    item["relevance_score"] = score
                    all_items.append(item)
        if verbose:
            log.info("  → Exa Search: %d статей найдено", sum(len(v) for v in exa_news.values()))

    log.info("Итого: получено %d, после фильтрации %d", total_fetched, len(all_items))

    all_items = deduplicate(all_items)
    log.info("После дедупликации: %d", len(all_items))

    # Сортировка по релевантности (самые релевантные сверху)
    all_items.sort(key=lambda x: x.get("relevance_score", 0), reverse=True)

    max_items = cfg.get("max_items", 30)
    all_items = all_items[:max_items]

    for item in all_items:
        t = item.get("topic", "macro")
        if t in grouped:
            grouped[t].append(item)

    return grouped


def main():
    parser = argparse.ArgumentParser(description="Алюминиевый дайджест")
    parser.add_argument("--dry-run", action="store_true", help="Без отправки, сохраняет digest.html")
    parser.add_argument("--cron", action="store_true", help="Режим cron (логи в stderr)")
    parser.add_argument("--verbose", "-v", action="store_true", help="Подробный вывод")
    parser.add_argument("--config", default="config.yaml", help="Путь к конфигу")
    args = parser.parse_args()

    cfg = load_config(args.config)
    setup_logging(cfg.get("log_file"), cron=args.cron)

    log = logging.getLogger(__name__)
    log.info("Запуск — %s", datetime.now().strftime("%Y-%m-%d %H:%M"))

    # Рыночные данные
    log.info("Загрузка рыночных данных...")
    market = get_market_data()

    if market["currencies"]:
        log.info("Курсы ЦБ: %s", ", ".join(
            f"{k}={v['value']}" for k, v in market["currencies"].items()
        ))
    if market["commodities"]:
        log.info("Commodities: %s", ", ".join(
            f"{k}=${v['price']}" for k, v in market["commodities"].items()
        ))
    if market["stocks"]:
        log.info("Склады LME: %s", market["stocks"])

    # Новости
    grouped = collect_items(cfg, verbose=args.verbose)
    total = sum(len(v) for v in grouped.values())
    log.info("Собрано %d новостей", total)

    html = build_html(grouped, TOPIC_LABELS, TOPIC_ORDER, market_data=market)

    if args.dry_run:
        out = BASE_DIR / "digest.html"
        out.write_text(html, encoding="utf-8")
        log.info("Сохранено: %s", out)
    else:
        subject = f"Алюминиевый дайджест — {datetime.now().strftime('%d.%m.%Y')}"
        ok = send_email(
            html,
            recipients=cfg.get("recipients", []),
            subject=subject,
            smtp_cfg=cfg.get("smtp", {}),
        )
        if ok:
            log.info("Дайджест отправлен")
        else:
            log.error("Не удалось отправить дайджест")
            sys.exit(1)

    close_browser()


if __name__ == "__main__":
    main()

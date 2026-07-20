"""
Модуль скрейпинга новостей через Playwright.
Извлекает статьи с сайтов, у которых нет RSS-лент.

Использует headless Chromium для рендеринга JS-страниц.
Каждый источник определяется URL + CSS-селекторами.
"""

import logging
import re
from datetime import datetime, timedelta
from typing import Optional
from urllib.parse import urljoin

from playwright.sync_api import sync_playwright, Page, Browser

log = logging.getLogger(__name__)

# Глобальный браузер (переиспользуется между вызовами)
_browser: Optional[Browser] = None


def _get_browser() -> Browser:
    """Возвращает или создаёт headless Chromium."""
    global _browser
    if _browser is None or not _browser.is_connected():
        pw = sync_playwright().start()
        _browser = pw.chromium.launch(
            headless=True,
            args=["--disable-gpu", "--no-sandbox"],
        )
    return _browser


def close_browser():
    """Закрывает браузер (вызывать при завершении)."""
    global _browser
    if _browser:
        _browser.close()
        _browser = None


def scrape_site(config: dict) -> list[dict]:
    """
    Скрейпит один сайт по конфигу.

    Args:
        config: dict с полями:
            url: str — страница для скрейпинга
            name: str — название источника
            topic: str — тема по умолчанию
            selectors: dict — CSS-селекторы:
                container: str — контейнер статьи
                title: str — заголовок внутри контейнера
                link: str — ссылка (или берётся из title/a)
                summary: str — саммари (опционально)
                date: str — дата (опционально)
            base_url: str — базовый URL для относительных ссылок
            wait_for: str — CSS-селектор для ожидания загрузки
            max_items: int — максимум статей
            url_include: str — regex: URL должен содержать
            url_exclude: str — regex: URL НЕ должен содержать

    Returns:
        list[dict] — статьи в формате {title, link, summary, published}
    """
    url = config["url"]
    name = config.get("name", url)
    selectors = config.get("selectors", {})
    base_url = config.get("base_url", url.rsplit("/", 1)[0])
    wait_for = config.get("wait_for")
    wait_until = config.get("wait_until", "domcontentloaded")
    delay_ms = config.get("delay_ms", 0)
    max_items = config.get("max_items", 15)
    url_include = config.get("url_include", "")
    url_exclude = config.get("url_exclude", "")

    log.info("Скрейпинг: %s (%s)", name, url)

    try:
        browser = _get_browser()
        page: Page = browser.new_page(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/125.0.0.0 Safari/537.36"
            )
        )

        try:
            page.goto(url, wait_until=wait_until, timeout=30000)

            # Дополнительная задержка для JS-рендеринга
            if delay_ms:
                page.wait_for_timeout(delay_ms)

            # Ждём конкретный элемент, если указан
            if wait_for:
                try:
                    page.wait_for_selector(wait_for, timeout=10000)
                except Exception:
                    log.warning("  wait_for '%s' не дождался, продолжаем", wait_for)

            # Извлекаем статьи
            items = _extract_items(page, config, base_url)

            # Фильтрация по URL (после извлечения)
            if url_include or url_exclude:
                items = _filter_by_url(items, url_include, url_exclude)

            items = items[:max_items]

            log.info("  → %d статей извлечено", len(items))
            return items

        finally:
            page.close()

    except Exception as e:
        log.error("  Ошибка скрейпинга %s: %s", name, e)
        return []


def _filter_by_url(items: list[dict], url_include: str, url_exclude: str) -> list[dict]:
    """Фильтрует статьи по URL-паттернам."""
    result = []
    for item in items:
        link = item.get("link", "")
        if url_include and not re.search(url_include, link):
            continue
        if url_exclude and re.search(url_exclude, link):
            continue
        result.append(item)
    return result


def _extract_items(page: Page, config: dict, base_url: str) -> list[dict]:
    """Извлекает статьи со страницы через Playwright evaluate."""
    selectors = config.get("selectors", {})
    container_sel = selectors.get("container", "article")
    title_sel = selectors.get("title", "h2, h3, h4, .title")
    link_sel = selectors.get("link", "a")
    summary_sel = selectors.get("summary", ".summary, .description, p")
    date_sel = selectors.get("date", "time, .date, .meta")

    return page.evaluate("""
        (args) => {
            const { containerSel, titleSel, linkSel, summarySel, dateSel, base_url } = args;
            const items = [];
            const seen = new Set();

            function safe(el, sel) {
                if (!sel || !el) return null;
                try { return el.querySelector(sel); } catch(e) { return null; }
            }

            // Ищем контейнеры
            let containers = [];
            if (containerSel) {
                try { containers = document.querySelectorAll(containerSel); } catch(e) {}
            }

            // Fallback: если контейнеров нет, ищем все ссылки с заголовками
            if (containers.length === 0) {
                const links = document.querySelectorAll('a[href]');
                links.forEach(link => {
                    const href = link.href || link.getAttribute('href');
                    if (!href || href === '#' || href.startsWith('javascript:')) return;
                    const text = link.textContent.trim();
                    if (text.length < 15 || text.length > 300) return;
                    // Пропускаем навигационные ссылки
                    const skipTexts = ['Читать подробнее', 'Показать еще', 'Подробнее', 'Read more', 'Show more', 'View all', 'Sign up', 'Back to'];
                    if (skipTexts.some(s => text.includes(s))) return;
                    if (seen.has(href)) return;
                    seen.add(href);
                    items.push({ title: text.substring(0, 200), link: href, summary: '', published: '' });
                });
                return items.slice(0, 20);
            }

            containers.forEach(container => {
                let title = '';
                const titleEl = safe(container, titleSel);
                if (titleEl) title = titleEl.textContent.trim();

                let link = '';
                if (linkSel) {
                    const linkEl = safe(container, linkSel);
                    if (linkEl) link = linkEl.href || linkEl.getAttribute('href') || '';
                }
                if (!link) {
                    const anyLink = safe(container, 'a[href]');
                    if (anyLink) link = anyLink.href || anyLink.getAttribute('href') || '';
                }

                if (!title || title.length < 10) return;
                if (!link || link === '#') return;

                const fullLink = link.startsWith('http') ? link : base_url + link;
                if (seen.has(fullLink)) return;
                seen.add(fullLink);

                let summary = '';
                if (summarySel) {
                    const summaryEl = safe(container, summarySel);
                    if (summaryEl) summary = summaryEl.textContent.trim().substring(0, 300);
                }

                let published = '';
                if (dateSel) {
                    const dateEl = safe(container, dateSel);
                    if (dateEl) published = dateEl.getAttribute('datetime') || dateEl.textContent.trim();
                }

                items.push({ title, link: fullLink, summary, published });
            });

            return items;
        }
    """, {
        "containerSel": container_sel,
        "titleSel": title_sel,
        "linkSel": link_sel,
        "summarySel": summary_sel,
        "dateSel": date_sel,
        "base_url": base_url,
    })


def _parse_date(date_str: str) -> Optional[datetime]:
    """Парсит дату из различных форматов."""
    if not date_str:
        return None

    date_str = date_str.strip()

    # Форматы дат
    formats = [
        "%Y-%m-%dT%H:%M:%S%z",   # 2026-07-11T14:30:00+03:00
        "%Y-%m-%dT%H:%M:%S",      # 2026-07-11T14:30:00
        "%Y-%m-%dT%H:%M:%SZ",     # 2026-07-11T14:30:00Z
        "%a, %d %b %Y %H:%M:%S %z",  # Fri, 11 Jul 2026 14:30:00 +0000
        "%a, %d %b %Y %H:%M:%S",  # Fri, 11 Jul 2026 14:30:00
        "%a, %d %b %Y",           # Fri, 11 Jul 2026
        "%d.%m.%y",                # 11.07.26
        "%d.%m.%Y",                # 11.07.2026
        "%d.%m",                   # 11.07 (без года — текущий год)
        "%Y-%m-%d",                # 2026-07-11
        "%d %b %Y",                # 11 Jul 2026
        "%d %b",                   # 11 Jul (без года)
    ]

    for fmt in formats:
        try:
            dt = datetime.strptime(date_str, fmt)
            # Если год не указан (1900 по умолчанию), используем текущий
            if dt.year == 1900:
                dt = dt.replace(year=datetime.now().year)
            return dt
        except ValueError:
            continue

    # Пробуем извлечь дату из строки с помощью regex
    # 06.07.26 или 06.07.2026
    m = re.search(r'(\d{1,2})\.(\d{1,2})\.(\d{2,4})', date_str)
    if m:
        day, month, year = m.groups()
        if len(year) == 2:
            year = '20' + year
        try:
            return datetime(int(year), int(month), int(day))
        except ValueError:
            pass

    # 06.07 (без года)
    m = re.search(r'(\d{1,2})\.(\d{1,2})(?!\.)', date_str)
    if m:
        day, month = m.groups()
        try:
            return datetime(datetime.now().year, int(month), int(day))
        except ValueError:
            pass

    return None


def scrape_all(scraper_sources: list[dict], max_age_days: int = 7) -> list[dict]:
    """
    Скрейпит все источники и возвращает объединённый список.

    Args:
        scraper_sources: список конфигов скрейперов из config.yaml
        max_age_days: максимум дней с момента публикации

    Returns:
        list[dict] — все статьи в формате {title, link, summary, published, source}
    """
    all_items = []
    filtered = 0
    cutoff = datetime.now() - timedelta(days=max_age_days)

    for src in scraper_sources:
        items = scrape_site(src)
        name = src.get("name", src.get("url", ""))
        topic = src.get("topic", "macro")
        for item in items:
            item["source"] = name
            item["topic_hint"] = topic
            # Фильтрация по дате
            pub_date = _parse_date(item.get("published", ""))
            if pub_date and pub_date < cutoff:
                filtered += 1
                continue
            all_items.append(item)

    if filtered:
        log.info("  Отфильтровано по дате (старше %d дн.): %d", max_age_days, filtered)

    return all_items

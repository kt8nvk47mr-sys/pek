"""
Получение рыночных данных: курсы валют, commodity-котировки, складские запасы.
Для снабженцев铝业: нефть, дизель, кокс, газ, электроэнергия.
"""

import logging
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta

import feedparser
import requests

log = logging.getLogger(__name__)

CBR_DAILY_URL = "https://www.cbr.ru/scripts/XML_daily.asp"

_RSS_URLS = {
    "commodities": "https://www.investing.com/rss/news_285.rss",
    "metals": "https://www.investing.com/rss/news_14.rss",
}


def fetch_cbr_rates() -> dict:
    """Курсы валют ЦБ РФ с изменением за день и неделю."""
    today = datetime.now()
    yesterday = today - timedelta(days=1)
    week_ago = today - timedelta(days=7)

    rates_today = _fetch_cbr_for_date(today)
    rates_yesterday = _fetch_cbr_for_date(yesterday)
    rates_week = _fetch_cbr_for_date(week_ago)

    # Добавляем изменение за день и неделю
    for code in rates_today:
        curr = rates_today[code]["value"]

        # Изменение за день
        if code in rates_yesterday:
            prev = rates_yesterday[code]["value"]
            change = curr - prev
            change_pct = (change / prev * 100) if prev else 0
            rates_today[code]["change"] = round(change, 4)
            rates_today[code]["change_pct"] = round(change_pct, 2)
        else:
            rates_today[code]["change"] = 0
            rates_today[code]["change_pct"] = 0

        # Изменение за неделю
        if code in rates_week:
            prev_week = rates_week[code]["value"]
            change_week = curr - prev_week
            change_week_pct = (change_week / prev_week * 100) if prev_week else 0
            rates_today[code]["change_week"] = round(change_week, 4)
            rates_today[code]["change_week_pct"] = round(change_week_pct, 2)
        else:
            rates_today[code]["change_week"] = 0
            rates_today[code]["change_week_pct"] = 0

    return rates_today


def _fetch_cbr_for_date(date: datetime) -> dict:
    """Загружает курсы ЦБ РФ за конкретную дату."""
    date_str = date.strftime("%d/%m/%Y")
    url = f"{CBR_DAILY_URL}?date_req={date_str}"
    try:
        resp = requests.get(url, timeout=10,
                            headers={"User-Agent": "RSS-Digest/1.0"})
        resp.raise_for_status()
        return _parse_cbr_xml(resp.text)
    except Exception as e:
        log.warning("Ошибка загрузки курсов ЦБ за %s: %s", date_str, e)
        return {}


def _parse_cbr_xml(xml_text: str) -> dict:
    root = ET.fromstring(xml_text)
    rates = {}
    for valute in root.findall(".//Valute"):
        code = valute.findtext("CharCode", "")
        if code in ("USD", "EUR", "CNY", "TRY"):
            nominal = int(valute.findtext("Nominal", "1"))
            value_str = valute.findtext("Value", "0").replace(",", ".")
            try:
                value = float(value_str) / nominal
            except ValueError:
                value = 0.0
            rates[code] = {
                "value": round(value, 4),
                "name": valute.findtext("Name", ""),
            }
    return rates


def fetch_commodity_prices() -> dict:
    """
    Извлекает цены на сырьё из RSS Investing.com:
    - Нефть (Brent, WTI)
    - Дизель
    - Газ природный
    - Алюминий
    - Медь
    - Кокс
    """
    result = {}

    # Определяем что ищем: (keyword, key, min_price, max_price)
    SEARCHES = [
        # Нефть
        ("brent", "oil_brent", 30, 200),
        ("crude oil", "oil_brent", 30, 200),
        ("wti", "oil_wti", 30, 200),
        ("нефть", "oil_brent", 30, 200),
        ("oil", "oil_brent", 30, 200),
        # Дизель
        ("diesel", "diesel", 30, 200),
        ("diesel fuel", "diesel", 30, 200),
        ("газойль", "diesel", 30, 200),
        # Газ
        ("natural gas", "gas", 1, 50),
        ("gas", "gas", 1, 50),
        ("природный газ", "gas", 1, 50),
        # Алюминий
        ("aluminum", "aluminum", 1500, 5000),
        ("aluminium", "aluminum", 1500, 5000),
        ("alumini", "aluminum", 1500, 5000),
        # Медь
        ("copper", "copper", 5000, 15000),
        ("медь", "copper", 5000, 15000),
        # Кокс
        ("coke", "coke", 50, 1000),
        ("petroleum coke", "coke", 50, 1000),
        ("кокс", "coke", 50, 1000),
        # Уголь
        ("coal", "coal", 30, 300),
        ("уголь", "coal", 30, 300),
    ]

    for feed_name, url in _RSS_URLS.items():
        try:
            resp = requests.get(url, timeout=10,
                                headers={"User-Agent": "RSS-Digest/1.0"})
            resp.raise_for_status()
            feed = feedparser.parse(resp.text)

            for entry in feed.entries[:50]:
                title = entry.get("title", "")
                summary = entry.get("summary", "")
                text = f"{title} {summary}".lower()

                for keyword, key, min_p, max_p in SEARCHES:
                    if key in result:
                        continue  # уже нашли
                    if keyword in text:
                        price = _extract_price(title, min_p, max_p)
                        if price:
                            result[key] = {
                                "price": price,
                                "source": title[:80],
                            }
                            break
        except Exception as e:
            log.warning("Не удалось загрузить %s: %s", feed_name, e)

    return result


def _extract_price(text: str, min_p: float = 0, max_p: float = 99999) -> float | None:
    """Извлекает цену из заголовка: '$82.50', '82,50', '$2,450'."""
    match = re.search(r'\$?([\d,]+\.?\d*)', text)
    if match:
        try:
            price = float(match.group(1).replace(",", ""))
            if min_p <= price <= max_p:
                return round(price, 2)
        except ValueError:
            pass
    return None


def fetch_lme_stocks() -> dict:
    """Запасы алюминия на складах LME."""
    try:
        resp = requests.get(
            "https://www.investing.com/rss/news_14.rss",
            timeout=10, headers={"User-Agent": "RSS-Digest/1.0"}
        )
        resp.raise_for_status()
        feed = feedparser.parse(resp.text)
        for entry in feed.entries[:30]:
            title = entry.get("title", "").lower()
            summary = entry.get("summary", "").lower()
            text = f"{title} {summary}"
            if "lme" in text and ("stock" in text or "warehouse" in text or "запас" in text):
                tonnes = _extract_tonnes(text)
                if tonnes:
                    return {"aluminum_tonnes": tonnes, "source": entry.get("title", "")[:80]}
    except Exception as e:
        log.warning("Не удалось получить запасы LME: %s", e)
    return {}


def _extract_tonnes(text: str) -> int | None:
    match = re.search(r'([\d,]+)\s*(?:ton|тонн)', text)
    if match:
        try:
            return int(match.group(1).replace(",", ""))
        except ValueError:
            pass
    return None


def get_market_data() -> dict:
    """Собирает все рыночные данные."""
    currencies = fetch_cbr_rates()
    commodities = fetch_commodity_prices()
    stocks = fetch_lme_stocks()

    return {
        "currencies": currencies,
        "commodities": commodities,
        "stocks": stocks,
    }

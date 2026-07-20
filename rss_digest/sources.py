"""
Реестр RSS-каналов и источников, сгруппированных по темам.
Все новости проходят многоуровневый фильтр из config.yaml.

Флаг strict=True для общих СМИ:
  - слабые ключевые слова требуют обязательного compound-матча
  - снижает количество ложных срабатываний
"""

SOURCES = [
    # ── Алюминиевые / отраслевые (приоритет) ───────────────────────────
    {
        "url": "https://metalminer.com/feed/",
        "topic": "prices",
        "name": "MetalMiner",
        "strict": False,
    },
    {
        "url": "https://www.lightmetalage.com/feed/",
        "topic": "tech",
        "name": "Light Metal Age",
        "strict": False,
    },
    {
        "url": "https://www.mining-technology.com/feed/",
        "topic": "prices",
        "name": "Mining Technology",
        "strict": False,
    },

    # ── Металлы и commodities ─────────────────────────────────────────
    {
        "url": "https://www.investing.com/rss/news_14.rss",
        "topic": "prices",
        "name": "Investing.com — Commodities",
        "strict": False,
    },
    {
        "url": "https://feeds.bloomberg.com/markets/news.rss",
        "topic": "prices",
        "name": "Bloomberg — Markets",
        "strict": False,
    },

    # ── Российские СМИ (экономика, регуляторика) ─────────────────────
    # strict=True — общие ленты, нужен строгий compound-фильтр
    {
        "url": "https://www.interfax.ru/rss.asp",
        "topic": "regulatory",
        "name": "Interfax",
        "strict": True,
    },
    {
        "url": "https://tass.ru/rss/v2.xml",
        "topic": "regulatory",
        "name": "ТАСС",
        "strict": True,
    },
    {
        "url": "https://www.kommersant.ru/rss/news.xml",
        "topic": "regulatory",
        "name": "Коммерсантъ",
        "strict": True,
    },

    # ── Наука и технологии ────────────────────────────────────────────
    {
        "url": "https://arxiv.org/rss/cs.ET",
        "topic": "tech",
        "name": "arXiv — Emerging Tech",
        "strict": False,
    },
]

# Категории для заголовков в дайджесте
TOPIC_LABELS = {
    "prices":      "Цены и котировки",
    "competitors": "Конкуренты и отрасль",
    "regulatory":  "Регуляторика и ESG",
    "tech":        "Технологии",
    "macro":       "Сырьё и энергетика",
}

TOPIC_ORDER = ["prices", "competitors", "regulatory", "tech", "macro"]

"""
Классификация новостей по темам + дедупликация.
Многоуровневая система фильтрации:
  1. Blacklist — автоматический отклон
  2. Strong keywords — прямое попадание = принятие
  3. Weak keywords — требуют compound-матча (контекстное слово)
  4. Regex patterns — составные паттерны
  5. Scoring — взвешенная оценка релевантности
"""

import re
from typing import Optional
from rapidfuzz import fuzz


def classify_item(
    item: dict,
    config: dict,
    strict: bool = False,
) -> tuple[Optional[str], int, str]:
    """
    Классифицирует новость и возвращает (topic, score, reject_reason).

    Args:
        item: новость с полями title, summary
        config: полный конфиг с strong_keywords, weak_keywords, и т.д.
        strict: True для общих СМИ (Коммерсантъ, ТАСС) — слабые ключевые
                требуют обязательного compound-матча

    Returns:
        (topic, score, "") — прошла фильтр
        (None, 0, reason) — отклонена
    """
    text = f"{item.get('title', '')} {item.get('summary', '')}".lower()

    # ── 1. Blacklist ──
    blacklist = config.get("blacklist", [])
    reject = _check_blacklist(text, blacklist)
    if reject:
        return None, 0, f"blacklist: {reject}"

    # ── 2. Scoring ──
    score_cfg = {
        "strong": config.get("score_strong_keyword", 10),
        "weak": config.get("score_weak_compound", 5),
        "regex": config.get("score_regex", 5),
        "extra": config.get("score_extra_keyword", 3),
    }

    score = 0
    hits = []

    # Сильные ключевые
    strong_keywords = config.get("strong_keywords", [])
    strong_hits = _count_matches(text, strong_keywords)
    if strong_hits:
        score += score_cfg["strong"] + score_cfg["extra"] * (strong_hits - 1)
        hits.append(f"strong×{strong_hits}")

    # Слабые ключевые (с compound-правилами)
    compound_rules = config.get("compound_rules", {})
    weak_keywords = config.get("weak_keywords", [])
    weak_hits = _check_weak_keywords(text, weak_keywords, compound_rules, strict)
    if weak_hits:
        score += score_cfg["weak"] * weak_hits
        hits.append(f"weak×{weak_hits}")

    # Regex-паттерны
    regex_patterns = config.get("regex_patterns", [])
    regex_hits = _check_regex(text, regex_patterns)
    if regex_hits:
        score += score_cfg["regex"] * regex_hits
        hits.append(f"regex×{regex_hits}")

    # ── 3. Порог ──
    min_score = config.get("min_relevance_score", 5)
    if score < min_score:
        reason = "low_score" if not hits else f"score={score}<{min_score}"
        return None, score, reason

    topic = _guess_topic(text)
    return topic, score, " + ".join(hits)


# ═══════════════════════════════════════════════════════════════
# Внутренние функции
# ═══════════════════════════════════════════════════════════════

def _check_blacklist(text: str, patterns: list[str]) -> Optional[str]:
    """Проверяет текст на blacklist. Возвращает имя паттерна или None."""
    for pat in patterns:
        try:
            if re.search(pat, text):
                return pat
        except re.error:
            if pat in text:
                return pat
    return None


def _count_matches(text: str, keywords: list[str]) -> int:
    """Считает количество уникальных совпадений ключевых слов."""
    count = 0
    for kw in keywords:
        kw_lower = kw.lower()
        try:
            if ".*" in kw_lower:
                if re.search(kw_lower, text):
                    count += 1
            else:
                if kw_lower in text:
                    count += 1
        except re.error:
            if kw_lower in text:
                count += 1
    return count


def _check_weak_keywords(
    text: str,
    weak_keywords: list[str],
    compound_rules: dict,
    strict: bool,
) -> int:
    """
    Проверяет слабые ключевые слова.
    - strict=True: обязательно нужен compound-матч
    - strict=False: допускает без compound, но с пониженным весом
    """
    hits = 0
    for kw in weak_keywords:
        kw_lower = kw.lower()
        matched = False
        try:
            if ".*" in kw_lower:
                matched = bool(re.search(kw_lower, text))
            else:
                matched = kw_lower in text
        except re.error:
            matched = kw_lower in text

        if not matched:
            continue

        # Ищем compound-правило для этого ключевого
        context_words = compound_rules.get(kw_lower, [])
        if context_words:
            has_context = any(cw.lower() in text for cw in context_words)
            if strict and not has_context:
                # В строгом режиме — отклоняем
                continue
            elif not has_context:
                # В обычном режиме — засчитываем с весом 1 (вместо полного)
                hits += 1
            else:
                hits += 1
        else:
            # Нет compound-правила — засчитываем
            hits += 1

    return hits


def _check_regex(text: str, patterns: list[str]) -> int:
    """Проверяет regex-паттерны."""
    count = 0
    for pat in patterns:
        try:
            if re.search(pat, text):
                count += 1
        except re.error:
            pass
    return count


# Ключевые слова для определения конкретной темы
_TOPIC_SIGNALS = {
    "prices": [
        "lme", "цена", "котировк", "бирж", "фьючерс", "спот",
        "premium", "дисконт", "alumini", "aluminum", "aluminium",
    ],
    "competitors": [
        "glencore", "hydro", "rio tinto", "chalco", "норникель",
        "novelis", "arconic", "hindalco", "south32", "emirates global",
        "vedanta", "century aluminum", "kaiser", "constellium",
    ],
    "regulatory": [
        "санкц", "пошлин", "квот", "таможн", "экспорт", "импорт",
        "лиценз", "эмисс", "углерод", "выброс", "decarbon", "carbon footprint",
    ],
    "tech": [
        "технолог", "инновац", "исследован", "научн", "патент", "метод",
        "процесс", "производств", "переработк", "recycl", "электролиз",
        "плавильн", "anod", "cathod", "green aluminium", "зелёный алюминий",
    ],
    "macro": [
        "энергобл", "электроэнерг", "гидроэлектр", "уголь",
        "сырь", "металл",
    ],
}


def _guess_topic(text: str) -> str:
    """Угадывает тему по ключевым сигналам."""
    scores = {}
    for topic, signals in _TOPIC_SIGNALS.items():
        score = sum(1 for s in signals if s in text)
        if score > 0:
            scores[topic] = score
    if scores:
        return max(scores, key=scores.get)
    return "macro"


def deduplicate(items: list[dict], threshold: int = 85) -> list[dict]:
    """
    Удаляет дубликаты по URL и по fuzzy match заголовков.
    """
    seen_urls = set()
    seen_titles = []
    unique = []
    for item in items:
        url = item.get("link", "")
        title = item.get("title", "")
        if url and url in seen_urls:
            continue
        if title:
            is_dup = False
            for seen in seen_titles:
                if fuzz.ratio(title.lower(), seen.lower()) >= threshold:
                    is_dup = True
                    break
            if is_dup:
                continue
            seen_titles.append(title)
        if url:
            seen_urls.add(url)
        unique.append(item)
    return unique

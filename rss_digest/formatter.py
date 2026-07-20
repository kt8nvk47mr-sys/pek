"""
Форматирование дайджеста в HTML-письмо.
Современный дизайн с CSS-токенами.
"""

from datetime import datetime
from jinja2 import Template

TEMPLATE = Template("""\
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Алюминиевый дайджест — {{ date }}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  /* ═══════════════════════════════════════════════════════
     CSS-токены (дизайн-система)
     ═══════════════════════════════════════════════════════ */
  :root {
    /* Цвета */
    --accent: #2563eb;
    --accent-hover: #1d4ed8;
    --accent-light: #eff6ff;
    --bg: #f8fafc;
    --surface: #ffffff;
    --surface-hover: #f1f5f9;
    --text: #0f172a;
    --text-secondary: #475569;
    --muted: #64748b;
    --border: #e2e8f0;
    --border-light: #f1f5f9;
    --success: #16a34a;
    --success-bg: #f0fdf4;
    --warning: #d97706;
    --warning-bg: #fffbeb;
    --error: #dc2626;
    --error-bg: #fef2f2;
    --info: #0ea5e9;
    --info-bg: #f0f9ff;

    /* Пространство */
    --space-1: 4px;
    --space-2: 8px;
    --space-3: 12px;
    --space-4: 16px;
    --space-5: 20px;
    --space-6: 24px;
    --space-8: 32px;
    --space-10: 40px;
    --space-12: 48px;

    /* Радиусы */
    --radius-sm: 6px;
    --radius-md: 8px;
    --radius-lg: 12px;
    --radius-xl: 16px;

    /* Тени */
    --shadow-sm: 0 1px 2px rgba(15,23,42,.04);
    --shadow-md: 0 1px 3px rgba(15,23,42,.06), 0 1px 2px rgba(15,23,42,.04);
    --shadow-lg: 0 4px 6px rgba(15,23,42,.05), 0 2px 4px rgba(15,23,42,.04);
    --shadow-xl: 0 10px 15px rgba(15,23,42,.06), 0 4px 6px rgba(15,23,42,.04);

    /* Типографика */
    --font-sans: 'Inter', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
    --text-xs: 11px;
    --text-sm: 13px;
    --text-base: 14px;
    --text-lg: 16px;
    --text-xl: 18px;
    --text-2xl: 22px;
    --text-3xl: 28px;
    --leading-tight: 1.25;
    --leading-normal: 1.5;
    --leading-relaxed: 1.65;
  }

  /* ═══════════════════════════════════════════════════════
     Базовые стили
     ═══════════════════════════════════════════════════════ */
  * { margin: 0; padding: 0; box-sizing: border-box; }

  body {
    font-family: var(--font-sans);
    font-size: var(--text-base);
    line-height: var(--leading-normal);
    color: var(--text);
    background: var(--bg);
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
  }

  a {
    color: var(--accent);
    text-decoration: none;
    transition: color 0.15s ease;
  }
  a:hover { color: var(--accent-hover); }

  /* ═══════════════════════════════════════════════════════
     Layout
     ═══════════════════════════════════════════════════════ */
  .container {
    max-width: 700px;
    margin: 0 auto;
    padding: var(--space-6);
  }

  /* ═══════════════════════════════════════════════════════
     Header — дата как главный элемент
     ═══════════════════════════════════════════════════════ */
  .header {
    background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
    color: #fff;
    padding: var(--space-8) var(--space-6) var(--space-6);
    border-radius: var(--radius-xl) var(--radius-xl) 0 0;
    position: relative;
    overflow: hidden;
  }
  .header::before {
    content: '';
    position: absolute;
    top: -50%;
    right: -20%;
    width: 300px;
    height: 300px;
    background: radial-gradient(circle, rgba(37,99,235,.15) 0%, transparent 70%);
    pointer-events: none;
  }
  .header-content {
    position: relative;
    z-index: 1;
    display: flex;
    align-items: flex-start;
    gap: var(--space-6);
  }
  .header-date-block {
    flex-shrink: 0;
    text-align: left;
  }
  .header-day-name {
    font-size: 24px;
    font-weight: 700;
    color: #60a5fa;
    letter-spacing: 0.02em;
    text-transform: uppercase;
    line-height: 1;
  }
  .header-day-num {
    font-size: 56px;
    font-weight: 700;
    line-height: 1;
    margin-top: 4px;
    font-variant-numeric: tabular-nums;
  }
  .header-month-year {
    font-size: 14px;
    font-weight: 500;
    color: rgba(255,255,255,.7);
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-top: 4px;
  }
  .header-info {
    flex: 1;
    padding-top: var(--space-2);
  }
  .header-title {
    font-size: 18px;
    font-weight: 600;
    color: #fff;
    margin-bottom: var(--space-2);
  }
  .header-divider {
    width: 100%;
    height: 1px;
    background: rgba(255,255,255,.15);
    margin: var(--space-3) 0;
  }
  .header-meta {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    font-size: 12px;
    color: rgba(255,255,255,.5);
  }
  .header-meta-dot {
    width: 4px;
    height: 4px;
    background: rgba(255,255,255,.3);
    border-radius: 50%;
  }
  .header-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(255,255,255,.1);
    padding: 6px 12px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 500;
    color: rgba(255,255,255,.8);
    margin-top: var(--space-3);
    text-decoration: none;
    transition: background 0.15s ease;
    cursor: pointer;
  }
  .header-badge:hover {
    background: rgba(255,255,255,.2);
  }
  .header-badge svg {
    width: 14px;
    height: 14px;
    stroke: #60a5fa;
    fill: none;
  }
  .header-highlight {
    margin-top: var(--space-3);
    padding: var(--space-3);
    background: rgba(251,191,36,.1);
    border-radius: var(--radius-sm);
    border-left: 2px solid #fbbf24;
  }
  .header-highlight-title {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 11px;
    font-weight: 600;
    color: #fbbf24;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 6px;
  }
  .header-highlight-title svg { width: 12px; height: 12px; }
  .header-highlight-item {
    font-size: 13px;
    line-height: 1.4;
    margin-bottom: 4px;
  }
  .header-highlight-item:last-child { margin-bottom: 0; }
  .header-highlight-item a {
    color: rgba(255,255,255,.9);
    text-decoration: none;
  }
  .header-highlight-item a:hover { color: #fff; text-decoration: underline; }
  .header-meta {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    margin-top: var(--space-2);
    font-size: var(--text-sm);
    color: rgba(255,255,255,.6);
  }
  .header-meta .dot {
    width: 4px;
    height: 4px;
    background: rgba(255,255,255,.4);
    border-radius: 50%;
  }

  /* ═══════════════════════════════════════════════════════
     Market Data
     ═══════════════════════════════════════════════════════ */
  .market {
    background: var(--surface);
    border: 1px solid var(--border);
    border-top: none;
    padding: var(--space-6);
  }
  .market-section {
    margin-bottom: var(--space-5);
  }
  .market-section:last-child { margin-bottom: 0; }
  .market-section-title {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    font-size: var(--text-xs);
    font-weight: 600;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: var(--space-3);
  }
  .market-section-title svg {
    width: 14px;
    height: 14px;
    stroke: var(--muted);
    fill: none;
  }
  .market-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
    gap: var(--space-3);
  }
  .market-card {
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: var(--space-3) var(--space-4);
    transition: all 0.15s ease;
  }
  .market-card:hover {
    border-color: var(--accent);
    box-shadow: var(--shadow-md);
  }
  .market-card-label {
    font-size: var(--text-xs);
    font-weight: 500;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 0.03em;
  }
  .market-card-value {
    font-size: var(--text-xl);
    font-weight: 700;
    color: var(--text);
    margin-top: var(--space-1);
    font-variant-numeric: tabular-nums;
  }
  .market-card-sub {
    font-size: 10px;
    color: var(--muted);
    margin-top: 2px;
    line-height: 1.3;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .market-card--alert {
    border-color: var(--warning);
    background: var(--warning-bg);
  }
  .market-card--alert .market-card-value { color: var(--warning); }
  .market-card-changes {
    display: flex;
    flex-direction: column;
    gap: 4px;
    margin-top: 6px;
    padding-top: 6px;
    border-top: 1px solid var(--border-light);
  }
  .market-card-change {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    font-size: 11px;
    font-weight: 600;
    padding: 3px 8px;
    border-radius: 4px;
  }
  .market-card-change svg { width: 12px; height: 12px; }
  .market-card-change.up {
    color: var(--error);
    background: var(--error-bg);
  }
  .market-card-change.down {
    color: var(--success);
    background: var(--success-bg);
  }
  .market-card-change.neutral {
    color: var(--muted);
    background: var(--border-light);
  }
  .market-card-change-label {
    font-size: 9px;
    font-weight: 500;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 0.05em;
    min-width: 36px;
  }

  /* ═══════════════════════════════════════════════════════
     News Sections
     ═══════════════════════════════════════════════════════ */
  .section {
    background: var(--surface);
    border: 1px solid var(--border);
    border-top: none;
    padding: var(--space-5) var(--space-6);
  }
  .section:last-of-type {
    border-radius: 0 0 var(--radius-xl) var(--radius-xl);
  }
  .section--prices { border-left: 3px solid var(--accent); }
  .section--competitors { border-left: 3px solid var(--success); }
  .section--regulatory { border-left: 3px solid var(--warning); }
  .section--tech { border-left: 3px solid #7c3aed; }
  .section--macro { border-left: 3px solid var(--error); }
  .section-header {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    padding-bottom: var(--space-4);
    border-bottom: 1px solid var(--border-light);
    margin-bottom: var(--space-4);
  }
  .section-icon {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 32px;
    height: 32px;
    background: var(--accent-light);
    border-radius: var(--radius-sm);
    flex-shrink: 0;
  }
  .section-icon svg {
    width: 16px;
    height: 16px;
    stroke: var(--accent);
    fill: none;
  }
  .section-title {
    font-size: var(--text-lg);
    font-weight: 600;
    color: var(--text);
    flex: 1;
  }
  .section-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-width: 24px;
    height: 24px;
    padding: 0 var(--space-2);
    background: var(--accent);
    color: #fff;
    font-size: var(--text-xs);
    font-weight: 600;
    border-radius: 12px;
    text-decoration: none;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
  }
  .section-badge:hover {
    transform: scale(1.05);
    box-shadow: var(--shadow-md);
  }

  /* ═══════════════════════════════════════════════════════
     News Items
     ═══════════════════════════════════════════════════════ */
  .news-item {
    padding: var(--space-4);
    border-radius: var(--radius-md);
    transition: background 0.15s ease;
    margin-bottom: var(--space-2);
  }
  .news-item:last-child { margin-bottom: 0; }
  .news-item:hover { background: var(--surface-hover); }
  .news-item-title {
    font-size: var(--text-base);
    font-weight: 600;
    line-height: var(--leading-tight);
  }
  .news-item-title a {
    color: var(--text);
    text-decoration: none;
  }
  .news-item-title a:hover { color: var(--accent); }
  .news-item-meta {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    margin-top: var(--space-2);
    font-size: var(--text-xs);
    color: var(--muted);
  }
  .news-item-meta .dot {
    width: 3px;
    height: 3px;
    background: var(--border);
    border-radius: 50%;
  }
  .news-item-source {
    font-weight: 500;
    color: var(--text-secondary);
  }
  .news-item-summary {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    line-height: var(--leading-relaxed);
    margin-top: var(--space-2);
  }

  /* ═══════════════════════════════════════════════════════
     Empty State
     ═══════════════════════════════════════════════════════ */
  .empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: var(--space-8) var(--space-4);
    text-align: center;
  }
  .empty-state-icon {
    width: 48px;
    height: 48px;
    background: var(--bg);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: var(--space-3);
  }
  .empty-state-icon svg {
    width: 24px;
    height: 24px;
    stroke: var(--muted);
    fill: none;
  }
  .empty-state-text {
    font-size: var(--text-sm);
    color: var(--muted);
  }
  .empty-state-sub {
    font-size: var(--text-xs);
    color: var(--muted);
    margin-top: var(--space-1);
  }

  /* ═══════════════════════════════════════════════════════
     Divider
     ═══════════════════════════════════════════════════════ */
  .divider {
    height: 1px;
    background: var(--border);
    margin: 0 var(--space-6);
  }

  /* ═══════════════════════════════════════════════════════
     Empty Note (объединённый)
     ═══════════════════════════════════════════════════════ */
  .section-empty-note {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-4) var(--space-6);
    font-size: var(--text-sm);
    color: var(--muted);
    background: var(--surface);
    border: 1px solid var(--border);
    border-top: none;
    border-radius: 0 0 var(--radius-xl) var(--radius-xl);
  }
  .section-empty-note svg {
    width: 14px;
    height: 14px;
    flex-shrink: 0;
  }

  /* ═══════════════════════════════════════════════════════
     Footer
     ═══════════════════════════════════════════════════════ */
  .footer {
    text-align: center;
    padding: var(--space-6);
    font-size: var(--text-xs);
    color: var(--muted);
  }
  .footer-meta {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: var(--space-3);
    margin-top: var(--space-2);
  }
  .footer-dot {
    width: 3px;
    height: 3px;
    background: var(--border);
    border-radius: 50%;
  }

  /* ═══════════════════════════════════════════════════════
     Responsive
     ═══════════════════════════════════════════════════════ */
  @media (max-width: 480px) {
    .container { padding: var(--space-4); }
    .header { padding: var(--space-6) var(--space-4); }
    .market { padding: var(--space-4); }
    .section { padding: var(--space-4); }
    .market-grid { grid-template-columns: repeat(2, 1fr); }
  }
</style>
</head>
<body>
<div class="container">

  {# ═══ Header ═══ #}
  <div class="header">
    <div class="header-content">
      <div class="header-date-block">
        <div class="header-day-name">{{ day_name }}</div>
        <div class="header-day-num">{{ day_num }}</div>
        <div class="header-month-year">{{ month_year }}</div>
      </div>
      <div class="header-info">
        <div class="header-title">Алюминиевый дайджест</div>
        <div class="header-divider"></div>
        <div class="header-meta">
          <span>ежедневный дайджест для снабженцев</span>
          <span class="header-meta-dot"></span>
          <span>РУСАЛ</span>
        </div>
        {% if top_news %}
        <div class="header-highlight">
          <div class="header-highlight-title">
            <svg viewBox="0 0 16 16" fill="none" stroke="#fbbf24" stroke-width="2"><path d="M8 1l2 5h5l-4 3 1.5 5L8 11l-4.5 3L5 9 1 6h5z"/></svg>
            Важно сегодня
          </div>
          {% for news in top_news[:2] %}
          <div class="header-highlight-item">
            <a href="{{ news.link }}">{{ news.title }}</a>
          </div>
          {% endfor %}
        </div>
        {% endif %}
        <a href="#news" class="header-badge">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/>
            <polyline points="14 2 14 8 20 8"/>
            <line x1="16" y1="13" x2="8" y2="13"/>
            <line x1="16" y1="17" x2="8" y2="17"/>
            <polyline points="10 9 9 9 8 9"/>
          </svg>
          {{ item_count }} материалов за сегодня
        </a>
      </div>
    </div>
  </div>

  {# ═══ Market Data ═══ #}
  {% if market %}
  <div class="market">
    {# Курсы валют #}
    {% if market.currencies %}
    <div class="market-section">
      <div class="market-section-title">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="12" cy="12" r="10"/>
          <path d="M12 6v12M8 10h8M8 14h8"/>
        </svg>
        Курсы валют (ЦБ РФ)
      </div>
      <div class="market-grid">
        {% for code, info in market.currencies.items() %}
        <div class="market-card">
          <div class="market-card-label">{{ code }}/RUB</div>
          <div class="market-card-value">{{ "%.2f"|format(info.value) }}</div>
          {% set change = info.get('change', 0) %}
          {% set change_pct = info.get('change_pct', 0) %}
          {% set change_w = info.get('change_week', 0) %}
          {% set change_w_pct = info.get('change_week_pct', 0) %}
          <div class="market-card-changes">
            <div class="market-card-change {{ 'up' if change > 0 else ('down' if change < 0 else 'neutral') }}">
              <span class="market-card-change-label">daily</span>
              {% if change > 0 %}
              <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2"><path d="M8 12V4M4 7l4-4 4 4"/></svg>
              +{{ "%.2f"|format(change) }} (+{{ "%.2f"|format(change_pct) }}%)
              {% elif change < 0 %}
              <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2"><path d="M8 4v8M4 9l4 4 4-4"/></svg>
              {{ "%.2f"|format(change) }} ({{ "%.2f"|format(change_pct) }}%)
              {% else %}
              —
              {% endif %}
            </div>
            <div class="market-card-change {{ 'up' if change_w > 0 else ('down' if change_w < 0 else 'neutral') }}">
              <span class="market-card-change-label">weekly</span>
              {% if change_w > 0 %}
              <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2"><path d="M8 12V4M4 7l4-4 4 4"/></svg>
              +{{ "%.2f"|format(change_w) }} (+{{ "%.2f"|format(change_w_pct) }}%)
              {% elif change_w < 0 %}
              <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2"><path d="M8 4v8M4 9l4 4 4-4"/></svg>
              {{ "%.2f"|format(change_w) }} ({{ "%.2f"|format(change_w_pct) }}%)
              {% else %}
              —
              {% endif %}
            </div>
          </div>
          <div class="market-card-sub">{{ info.name }}</div>
        </div>
        {% endfor %}
      </div>
    </div>
    {% endif %}

    {# Commodities #}
    {% if market.commodities %}
    <div class="market-section">
      <div class="market-section-title">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
          <path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/>
        </svg>
        Сырьё и энергоносители
      </div>
      <div class="market-grid">
        {% set labels = {
          "oil_brent": "Brent", "oil_wti": "WTI", "diesel": "Дизель",
          "gas": "Газ", "aluminum": "Al", "copper": "Cu",
          "coke": "Кокс", "coal": "Уголь"
        } %}
        {% for key, info in market.commodities.items() %}
        <div class="market-card">
          <div class="market-card-label">{{ labels.get(key, key) }}</div>
          <div class="market-card-value">${{ info.price }}</div>
          <div class="market-card-sub">{{ info.source[:40] }}</div>
        </div>
        {% endfor %}
      </div>
    </div>
    {% endif %}

    {# Складские запасы #}
    {% if market.stocks and market.stocks.aluminum_tonnes %}
    <div class="market-section">
      <div class="market-section-title">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
          <path d="M21 16V8a2 2 0 00-1-1.73l-7-4a2 2 0 00-2 0l-7 4A2 2 0 003 8v8a2 2 0 001 1.73l7 4a2 2 0 002 0l7-4A2 2 0 0021 16z"/>
          <polyline points="3.27 6.96 12 12.01 20.73 6.96"/>
          <line x1="12" y1="22.08" x2="12" y2="12"/>
        </svg>
        Складские запасы LME
      </div>
      <div class="market-grid">
        <div class="market-card market-card--alert">
          <div class="market-card-label">Al запасы</div>
          <div class="market-card-value">{{ "{:,}".format(market.stocks.aluminum_tonnes) }} т</div>
          <div class="market-card-sub">{{ market.stocks.source[:50] }}</div>
        </div>
      </div>
    </div>
    {% endif %}
  </div>
  {% endif %}

  {# ═══ Divider ═══ #}
  <div class="divider"></div>

  {# ═══ News Sections ═══ #}
  {% set icons = {
    "prices": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>',
    "competitors": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M2 20h20"/><path d="M5 20V8l7-5 7 5v12"/><path d="M9 20v-6h6v6"/><path d="M10 10h4"/></svg>',
    "regulatory": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="3" x2="12" y2="21"/><polyline points="3 8 12 3 21 8"/><path d="M3 8l3 8h0a3 3 0 006 0h0l3-8"/><path d="M15 8l3 8h0a3 3 0 006 0h0l3-8"/></svg>',
    "tech": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="2"/><ellipse cx="12" cy="12" rx="10" ry="4"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(60 12 12)"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(-60 12 12)"/></svg>',
    "macro": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>'
  } %}

  {# Считаем пустые темы через set #}
  {% set empty_count = 0 %}
  {% set empty_list = "" %}
  {% for topic_key, topic_label, topic_items in sections %}
    {% if not topic_items %}
      {% set empty_count = empty_count + 1 %}
      {% set empty_list = empty_list + topic_label + ", " %}
    {% endif %}
  {% endfor %}
  {% set has_news = sections | selectattr("2") | list | length > 0 %}

  <div id="news">
  {# Показываем только секции с новостями #}
  {% for topic_key, topic_label, topic_items in sections %}
    {% if topic_items %}
  <div class="section section--{{ topic_key }}">
    <div class="section-header">
      <div class="section-icon">{{ icons.get(topic_key, icons.macro) }}</div>
      <div class="section-title">{{ topic_label }}</div>
      <a href="#news" class="section-badge">{{ topic_items|length }}</a>
    </div>
      {% for item in topic_items %}
      <div class="news-item">
        <div class="news-item-title">
          <a href="{{ item.link }}">{{ item.title }}</a>
        </div>
        <div class="news-item-meta">
          <span class="news-item-source">{{ item.source }}</span>
          <span class="dot"></span>
          <span>{{ _relative_date(item.published) }}</span>
        </div>
        {% if item.summary %}
        <div class="news-item-summary">{{ _truncate_summary(item.summary, 150) }}</div>
        {% endif %}
      </div>
      {% endfor %}
  </div>
    {% endif %}
  {% endfor %}

  {# Объединённый empty state #}
  {% if not has_news %}
  <div class="section">
    <div class="empty-state">
      <div class="empty-state-icon">
        <svg viewBox="0 0 24 24" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="12" cy="12" r="10"/>
          <path d="M8 15h8M9.5 9h.01M14.5 9h.01"/>
        </svg>
      </div>
      <div class="empty-state-text">Нет новых материалов за сегодня</div>
    </div>
  </div>
  {% elif empty_count > 0 %}
  <div class="section-empty-note">
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5">
      <circle cx="8" cy="8" r="7"/>
      <path d="M8 5v3M8 10.5v.5"/>
    </svg>
    По темам «{{ empty_list[:-2] }}» пока нет новостей.
  </div>
  {% endif %}
  </div>

  {# ═══ Footer ═══ #}
  <div class="footer">
    <div>Сформировано автоматически</div>
    <div class="footer-meta">
      <span>{{ date }}</span>
      <span class="footer-dot"></span>
      <span>{{ sources_count }} источников</span>
      <span class="footer-dot"></span>
      <span>обновлено {{ update_time }}</span>
    </div>
  </div>

</div>
</body>
</html>
""")


def _relative_date(date_str: str) -> str:
    """Преобразует дату в относительный формат: 'сегодня', 'вчера', 'DD.MM'."""
    try:
        # Пробуем разные форматы
        for fmt in ("%a, %d %b %Y %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%d.%m.%Y"):
            try:
                dt = datetime.strptime(date_str.strip(), fmt)
                break
            except ValueError:
                continue
        else:
            return date_str[:16]  # fallback

        now = datetime.now()
        delta = now.date() - dt.date()

        if delta.days == 0:
            return f"сегодня, {dt.strftime('%H:%M')}"
        elif delta.days == 1:
            return f"вчера, {dt.strftime('%H:%M')}"
        elif delta.days < 7:
            days = ["понедельник", "вторник", "среда", "четверг", "пятница", "суббота", "воскресенье"]
            return f"{days[dt.weekday()]}, {dt.strftime('%H:%M')}"
        else:
            return dt.strftime("%d.%m, %H:%M")
    except Exception:
        return date_str[:16]


def _truncate_summary(text: str, max_len: int = 150) -> str:
    """Обрезает саммари до max_len символов."""
    if not text or len(text) <= max_len:
        return text
    return text[:max_len].rsplit(" ", 1)[0] + "…"


def build_html(
    grouped: dict[str, list[dict]],
    topic_labels: dict[str, str],
    topic_order: list[str],
    market_data: dict | None = None,
    date: str | None = None,
) -> str:
    if date is None:
        now = datetime.now()
    else:
        # Парсим дату из строки DD.MM.YYYY
        now = datetime.strptime(date, "%d.%m.%Y")

    # Русские названия дней недели
    day_names = {
        0: "понедельник",
        1: "вторник",
        2: "среда",
        3: "четверг",
        4: "пятница",
        5: "суббота",
        6: "воскресенье",
    }

    # Русские названия месяцев
    month_names = {
        1: "января", 2: "февраля", 3: "марта", 4: "апреля",
        5: "мая", 6: "июня", 7: "июля", 8: "августа",
        9: "сентября", 10: "октября", 11: "ноября", 12: "декабря",
    }

    date_str = now.strftime("%d.%m.%Y")
    day_name = day_names[now.weekday()].upper()
    day_num = str(now.day)
    month_year = f"{month_names[now.month]} {now.year}"

    sections = []
    total = 0
    all_items = []
    for key in topic_order:
        items = grouped.get(key, [])
        total += len(items)
        sections.append((key, topic_labels.get(key, key), items))
        all_items.extend(items)

    # Топ-2 новости для шапки (самые свежие)
    top_news = sorted(all_items, key=lambda x: x.get("published", ""), reverse=True)[:2]

    # Количество источников
    sources_count = len(set(item.get("source", "") for item in all_items))

    # Время обновления
    update_time = datetime.now().strftime("%H:%M")

    return TEMPLATE.render(
        date=date_str,
        day_name=day_name,
        day_num=day_num,
        month_year=month_year,
        sections=sections,
        item_count=total,
        market=market_data,
        top_news=top_news,
        sources_count=sources_count,
        update_time=update_time,
        _relative_date=_relative_date,
        _truncate_summary=_truncate_summary,
    )

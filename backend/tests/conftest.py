"""Shared fixtures for pricing_service tests."""
import sqlite3
from pathlib import Path

import pytest


@pytest.fixture
def in_memory_db():
    """In-memory SQLite DB with contract_pricing_formulas and market_prices tables."""
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE contract_pricing_formulas (
            formula_id TEXT,
            contract_id TEXT,
            supplier_id TEXT,
            formula_type TEXT,
            base_price_component TEXT,
            base_price_value REAL,
            currency TEXT DEFAULT 'RUB',
            indexation_method TEXT,
            indexation_index TEXT,
            indexation_frequency TEXT,
            premium_or_discount REAL,
            premium_pct REAL,
            volume_discount_threshold_tons REAL,
            volume_discount_pct REAL,
            penalty_per_day_pct REAL,
            logistics_included TEXT,
            logistics_cost_per_ton REAL,
            currency_hedge TEXT,
            valid_from TEXT,
            valid_to TEXT,
            is_active INTEGER DEFAULT 1,
            notes TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE market_prices (
            date TEXT,
            region TEXT,
            grade TEXT,
            price_usd_per_mt REAL,
            price_rub_per_ton REAL,
            source TEXT,
            basis TEXT,
            notes TEXT
        )
    """)

    yield conn
    conn.close()


@pytest.fixture
def sample_formulas():
    """Three representative formula types: fixed, floating, hybrid."""
    return {
        "fixed": {
            "formula_id": "F-001",
            "contract_id": "CTR-001",
            "supplier_id": "SUP-001",
            "formula_type": "fixed",
            "base_price_component": "Фиксированная",
            "base_price_value": 50000.0,
            "currency": "RUB",
            "indexation_method": None,
            "indexation_index": None,
            "indexation_frequency": None,
            "premium_or_discount": 3.0,
            "premium_pct": None,
            "volume_discount_threshold_tons": 1000.0,
            "volume_discount_pct": 2.0,
            "penalty_per_day_pct": 0.1,
            "logistics_included": "да",
            "logistics_cost_per_ton": None,
            "valid_from": "2025-01-01",
            "valid_to": "2025-12-31",
            "is_active": 1,
            "notes": "Базовый контракт",
        },
        "floating_fx": {
            "formula_id": "F-002",
            "contract_id": "CTR-002",
            "supplier_id": "SUP-002",
            "formula_type": "floating",
            "base_price_component": "USD-привязка",
            "base_price_value": 600.0,
            "currency": "USD",
            "indexation_method": "FX",
            "indexation_index": "курс USD/RUB",
            "indexation_frequency": "ежемесячно",
            "premium_or_discount": None,
            "premium_pct": None,
            "volume_discount_threshold_tons": None,
            "volume_discount_pct": None,
            "penalty_per_day_pct": 0.05,
            "logistics_included": "нет",
            "logistics_cost_per_ton": 3500.0,
            "valid_from": "2025-01-01",
            "valid_to": "2025-12-31",
            "is_active": 1,
            "notes": "Плавающий по FX",
        },
        "floating_cpi": {
            "formula_id": "F-003",
            "contract_id": "CTR-003",
            "supplier_id": "SUP-001",
            "formula_type": "floating",
            "base_price_component": "CPI-индексация",
            "base_price_value": 55000.0,
            "currency": "RUB",
            "indexation_method": "CPI",
            "indexation_index": "ИЦП",
            "indexation_frequency": "ежеквартально",
            "premium_or_discount": -2.0,
            "premium_pct": None,
            "volume_discount_threshold_tons": 800.0,
            "volume_discount_pct": 1.5,
            "penalty_per_day_pct": None,
            "logistics_included": "да",
            "logistics_cost_per_ton": None,
            "valid_from": "2025-01-01",
            "valid_to": "2025-12-31",
            "is_active": 1,
            "notes": "Плавающий по CPI",
        },
        "hybrid": {
            "formula_id": "F-004",
            "contract_id": "CTR-004",
            "supplier_id": "SUP-003",
            "formula_type": "hybrid",
            "base_price_component": "Гибридная",
            "base_price_value": 52000.0,
            "currency": "RUB",
            "indexation_method": "сырьё",
            "indexation_index": "LME алюминий",
            "indexation_frequency": "ежемесячно",
            "premium_or_discount": 1.5,
            "premium_pct": None,
            "volume_discount_threshold_tons": 1200.0,
            "volume_discount_pct": 3.0,
            "penalty_per_day_pct": 0.08,
            "logistics_included": "нет",
            "logistics_cost_per_ton": 4200.0,
            "valid_from": "2025-01-01",
            "valid_to": "2025-12-31",
            "is_active": 1,
            "notes": "Гибридная формула",
        },
    }

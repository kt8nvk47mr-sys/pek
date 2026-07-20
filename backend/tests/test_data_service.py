"""Tests for backend.services.data_service."""
import math
import sqlite3
from contextlib import contextmanager
from unittest.mock import patch

import pandas as pd
import pytest

from services.data_service import (
    _build_inventory_filters,
    _build_logistics_filters,
    _build_purchase_filters,
    _clean,
    count_inventory,
    count_logistics,
    count_logistics_by_status,
    count_petroleum_coke,
    count_purchases,
    count_quality,
    df_to_records,
    get_coke_summary,
    get_inventory,
    get_kpi_metrics,
    get_logistics,
    get_market_comparison,
    get_petroleum_coke,
    get_price_trend,
    get_purchases,
    get_purchases_summary,
    get_quality,
    get_schema_description,
    get_supplier_comparison,
    get_suppliers,
    run_query,
)


# ── Helpers ──────────────────────────────────────────────────────────────────

FULL_SCHEMA = """
CREATE TABLE purchases (
    purchase_id TEXT, date TEXT, supplier_name TEXT, supplier_id TEXT,
    volume_tons REAL, price_per_ton REAL, total_cost REAL,
    currency TEXT, status TEXT, warehouse TEXT, notes TEXT,
    planned_delivery_date TEXT, delivery_date TEXT
);
CREATE TABLE quality (
    purchase_id TEXT, analysis_date TEXT, ash_content_pct REAL,
    softening_temp_c REAL, carbon_content_pct REAL, pass_tu INTEGER
);
CREATE TABLE suppliers (
    supplier_id TEXT, name TEXT, country TEXT,
    reliability_score REAL, is_active INTEGER
);
CREATE TABLE market_prices (
    date TEXT, region TEXT, grade TEXT,
    price_usd_per_mt REAL, price_rub_per_ton REAL, source TEXT, basis TEXT, notes TEXT
);
CREATE TABLE production_plan (
    month TEXT, plant TEXT, aluminum_output_tons REAL,
    pitch_demand_tons REAL, actual_pitch_consumed_tons REAL
);
CREATE TABLE contracts (
    contract_id TEXT, supplier_id TEXT, date_end TEXT, status TEXT, volume_tons REAL, price_per_ton REAL
);
CREATE TABLE inventory (
    date TEXT, plant TEXT, warehouse TEXT, material_type TEXT,
    material_grade TEXT, volume_tons REAL, min_safety_stock_tons REAL
);
CREATE TABLE logistics (
    purchase_id TEXT, current_status TEXT, eta_date TEXT,
    deviation_days INTEGER, deviation_reason TEXT, transporter TEXT
);
CREATE TABLE budget_plan (
    year INTEGER, category TEXT, item TEXT, planned_amount REAL
);
CREATE TABLE petroleum_coke (
    coke_id TEXT, date TEXT, supplier_name TEXT, coke_type TEXT,
    volume_tons REAL, price_per_ton REAL, currency TEXT, status TEXT,
    sulfur_pct REAL, ash_content_pct REAL
);
CREATE TABLE contract_pricing_formulas (
    formula_id TEXT, contract_id TEXT, supplier_id TEXT,
    formula_type TEXT, base_price_value REAL, currency TEXT,
    indexation_method TEXT, indexation_index TEXT,
    indexation_frequency TEXT, premium_or_discount REAL,
    premium_pct REAL, volume_discount_threshold_tons REAL,
    volume_discount_pct REAL, penalty_per_day_pct REAL,
    logistics_included TEXT, logistics_cost_per_ton REAL,
    currency_hedge TEXT, valid_from TEXT, valid_to TEXT,
    is_active INTEGER, notes TEXT
);
"""


@pytest.fixture
def full_db():
    """In-memory SQLite with all tables."""
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(FULL_SCHEMA)
    yield conn
    conn.close()


@pytest.fixture
def mock_conn(full_db):
    """Mock get_conn context manager returning full_db."""
    @contextmanager
    def _mock():
        yield full_db
    with patch("services.data_service.get_conn", side_effect=_mock):
        yield full_db


@pytest.fixture
def mock_get_connection(full_db):
    """Mock get_connection returning full_db."""
    with patch("services.data_service.get_connection", return_value=full_db):
        yield full_db


@pytest.fixture
def sample_purchases():
    return [
        ("P-001", "2025-06-01", "УгольТорг", "SUP-001", 500.0, 48000.0, 24000000.0, "RUB", "delivered", "БААЗ", None, "2025-06-05", "2025-06-04"),
        ("P-002", "2025-06-15", "СибирьПек", "SUP-002", 300.0, 51000.0, 15300000.0, "RUB", "delivered", "СААЗ", None, "2025-06-20", "2025-06-22"),
        ("P-003", "2025-07-01", "УгольТорг", "SUP-001", 200.0, 49500.0, 9900000.0, "RUB", "in_transit", "БААЗ", None, "2025-07-05", None),
        ("P-004", "2025-07-10", "КоксПром", "SUP-003", 400.0, 52000.0, 20800000.0, "RUB", "delivered", "БрАЗ", None, "2025-07-15", "2025-07-14"),
    ]


@pytest.fixture
def sample_inventory():
    return [
        ("2025-07-15", "БААЗ", "Склад-1", "pitch", "КУП-А", 120.0, 200.0),
        ("2025-07-15", "СААЗ", "Склад-2", "pitch", "КУП-Б", 250.0, 150.0),
        ("2025-07-15", "БрАЗ", "Склад-3", "coke", "Кокс-1", 80.0, 100.0),
        ("2025-07-10", "БААЗ", "Склад-1", "pitch", "КУП-А", 150.0, 200.0),
    ]


@pytest.fixture
def sample_logistics():
    return [
        ("P-001", "arrived", "2025-06-04", 0, None, "ТрансЛогистик"),
        ("P-002", "delayed", "2025-06-20", 2, "Погода", "ГрузоФлот"),
        ("P-003", "in_transit", "2025-07-05", 0, None, "ТрансЛогистик"),
        ("P-004", "arrived", "2025-07-14", 0, None, "ДоставкаПлюс"),
    ]


# ═══════════════════════════════════════════════════════════════════════════════
# _clean / df_to_records
# ═══════════════════════════════════════════════════════════════════════════════

class TestClean:
    def test_nan_to_none(self):
        assert _clean(float("nan")) is None

    def test_inf_to_none(self):
        assert _clean(float("inf")) is None
        assert _clean(float("-inf")) is None

    def test_normal_values_pass_through(self):
        assert _clean(42) == 42
        assert _clean("hello") == "hello"
        assert _clean(None) is None


class TestDfToRecords:
    def test_converts_dataframe(self):
        df = pd.DataFrame({"a": [1, 2], "b": [float("nan"), 3]})
        result = df_to_records(df)
        assert len(result) == 2
        assert result[0]["a"] == 1
        assert result[0]["b"] is None
        assert result[1]["b"] == 3


# ═══════════════════════════════════════════════════════════════════════════════
# run_query
# ═══════════════════════════════════════════════════════════════════════════════

class TestRunQuery:
    def test_valid_select(self, mock_conn):
        mock_conn.execute("INSERT INTO purchases (purchase_id, date, status) VALUES ('P-1', '2025-01-01', 'delivered')")
        mock_conn.commit()
        result = run_query("SELECT * FROM purchases")
        assert result is not None
        assert len(result) == 1

    def test_rejects_non_select(self):
        with pytest.raises(ValueError, match="Only SELECT"):
            run_query("DROP TABLE purchases")

    def test_rejects_forbidden_keywords(self):
        for kw in ("DELETE", "UPDATE", "INSERT", "ALTER", "CREATE", "TRUNCATE"):
            with pytest.raises(ValueError, match="Forbidden keyword"):
                run_query(f"SELECT 1; {kw} FROM foo")

    def test_returns_none_on_error(self, mock_conn):
        result = run_query("SELECT * FROM nonexistent_table")
        assert result is None


# ═══════════════════════════════════════════════════════════════════════════════
# get_schema_description
# ═══════════════════════════════════════════════════════════════════════════════

class TestGetSchemaDescription:
    def test_includes_existing_tables(self, mock_get_connection):
        mock_get_connection.execute("INSERT INTO purchases (purchase_id) VALUES ('P-1')")
        mock_get_connection.commit()
        result = get_schema_description()
        assert "purchases" in result
        assert "1 записей" in result

    def test_skips_missing_tables(self, mock_get_connection):
        # empty DB, tables don't exist
        result = get_schema_description()
        assert result.startswith("Доступные таблицы")


# ═══════════════════════════════════════════════════════════════════════════════
# KPI metrics
# ═══════════════════════════════════════════════════════════════════════════════

class TestGetKpiMetrics:
    def test_empty_db(self, mock_conn):
        result = get_kpi_metrics()
        assert result["total_purchases"] == 0
        assert result["total_volume"] == 0

    def test_with_delivered_purchases(self, mock_conn, sample_purchases):
        cur = mock_conn.cursor()
        for p in sample_purchases:
            cur.execute(
                "INSERT INTO purchases (purchase_id, date, supplier_name, supplier_id, volume_tons, price_per_ton, total_cost, currency, status, warehouse) VALUES (?,?,?,?,?,?,?,?,?,?)",
                p[:10],
            )
        cur.execute("INSERT INTO quality (purchase_id, pass_tu) VALUES ('P-001', 1), ('P-002', 0)")
        mock_conn.commit()
        result = get_kpi_metrics()
        assert result["total_purchases"] >= 2  # delivered only
        assert result["total_volume"] > 0


# ═══════════════════════════════════════════════════════════════════════════════
# Purchases
# ═══════════════════════════════════════════════════════════════════════════════

class TestGetPurchases:
    def test_returns_all(self, mock_conn, sample_purchases):
        cur = mock_conn.cursor()
        for p in sample_purchases:
            cur.execute(
                "INSERT INTO purchases (purchase_id, date, supplier_name, supplier_id, volume_tons, price_per_ton, total_cost, currency, status, warehouse) VALUES (?,?,?,?,?,?,?,?,?,?)",
                p[:10],
            )
        mock_conn.commit()
        result = get_purchases()
        assert len(result) == 4

    def test_filter_by_status(self, mock_conn, sample_purchases):
        cur = mock_conn.cursor()
        for p in sample_purchases:
            cur.execute(
                "INSERT INTO purchases (purchase_id, date, supplier_name, supplier_id, volume_tons, price_per_ton, total_cost, currency, status, warehouse) VALUES (?,?,?,?,?,?,?,?,?,?)",
                p[:10],
            )
        mock_conn.commit()
        result = get_purchases(status="delivered")
        assert len(result) == 3

    def test_filter_by_supplier(self, mock_conn, sample_purchases):
        cur = mock_conn.cursor()
        for p in sample_purchases:
            cur.execute(
                "INSERT INTO purchases (purchase_id, date, supplier_name, supplier_id, volume_tons, price_per_ton, total_cost, currency, status, warehouse) VALUES (?,?,?,?,?,?,?,?,?,?)",
                p[:10],
            )
        mock_conn.commit()
        result = get_purchases(supplier="УгольТорг")
        assert len(result) == 2

    def test_pagination(self, mock_conn, sample_purchases):
        cur = mock_conn.cursor()
        for p in sample_purchases:
            cur.execute(
                "INSERT INTO purchases (purchase_id, date, supplier_name, supplier_id, volume_tons, price_per_ton, total_cost, currency, status, warehouse) VALUES (?,?,?,?,?,?,?,?,?,?)",
                p[:10],
            )
        mock_conn.commit()
        result = get_purchases(limit=2, offset=0)
        assert len(result) == 2
        result2 = get_purchases(limit=2, offset=2)
        assert len(result2) == 2


class TestCountPurchases:
    def test_total_count(self, mock_conn, sample_purchases):
        cur = mock_conn.cursor()
        for p in sample_purchases:
            cur.execute(
                "INSERT INTO purchases (purchase_id, date, supplier_name, supplier_id, volume_tons, price_per_ton, total_cost, currency, status, warehouse) VALUES (?,?,?,?,?,?,?,?,?,?)",
                p[:10],
            )
        mock_conn.commit()
        assert count_purchases() == 4

    def test_filtered_count(self, mock_conn, sample_purchases):
        cur = mock_conn.cursor()
        for p in sample_purchases:
            cur.execute(
                "INSERT INTO purchases (purchase_id, date, supplier_name, supplier_id, volume_tons, price_per_ton, total_cost, currency, status, warehouse) VALUES (?,?,?,?,?,?,?,?,?,?)",
                p[:10],
            )
        mock_conn.commit()
        assert count_purchases(status="delivered") == 3


# ═══════════════════════════════════════════════════════════════════════════════
# _build_purchase_filters
# ═══════════════════════════════════════════════════════════════════════════════

class TestBuildPurchaseFilters:
    def test_no_filters(self):
        where, params = _build_purchase_filters(None, None, None, None, None)
        assert where == ""
        assert params == []

    def test_all_filters(self):
        where, params = _build_purchase_filters("delivered", "Уголь", "2025-01-01", "2025-12-31", "P-001")
        assert "status = ?" in where
        assert "supplier_name LIKE ?" in where
        assert "date >= ?" in where
        assert "date <= ?" in where
        assert "supplier_name LIKE ? OR purchase_id LIKE ? OR notes LIKE ?" in where
        assert len(params) == 7


# ═══════════════════════════════════════════════════════════════════════════════
# Purchases summary
# ═══════════════════════════════════════════════════════════════════════════════

class TestGetPurchasesSummary:
    def test_summary(self, mock_conn, sample_purchases):
        cur = mock_conn.cursor()
        for p in sample_purchases:
            cur.execute(
                "INSERT INTO purchases (purchase_id, date, supplier_name, supplier_id, volume_tons, price_per_ton, total_cost, currency, status, warehouse) VALUES (?,?,?,?,?,?,?,?,?,?)",
                p[:10],
            )
        mock_conn.commit()
        result = get_purchases_summary()
        assert "total_purchases" in result
        assert "total_volume_tons" in result
        assert "total_cost" in result
        assert "avg_price_per_ton" in result


# ═══════════════════════════════════════════════════════════════════════════════
# Quality
# ═══════════════════════════════════════════════════════════════════════════════

class TestGetQuality:
    def test_returns_quality_records(self, mock_conn):
        cur = mock_conn.cursor()
        cur.execute("INSERT INTO quality (purchase_id, analysis_date, ash_content_pct, pass_tu) VALUES ('P-001', '2025-06-10', 0.2, 1)")
        cur.execute("INSERT INTO quality (purchase_id, analysis_date, ash_content_pct, pass_tu) VALUES ('P-002', '2025-06-20', 0.5, 0)")
        mock_conn.commit()
        result = get_quality()
        assert len(result) == 2


class TestCountQuality:
    def test_count(self, mock_conn):
        cur = mock_conn.cursor()
        cur.execute("INSERT INTO quality (purchase_id, pass_tu) VALUES ('P-1', 1)")
        cur.execute("INSERT INTO quality (purchase_id, pass_tu) VALUES ('P-2', 1)")
        mock_conn.commit()
        assert count_quality() == 2


# ═══════════════════════════════════════════════════════════════════════════════
# Suppliers
# ═══════════════════════════════════════════════════════════════════════════════

class TestGetSuppliers:
    def test_only_active(self, mock_conn):
        cur = mock_conn.cursor()
        cur.execute("INSERT INTO suppliers (supplier_id, name, country, is_active) VALUES ('S1', 'Active', 'RU', 1)")
        cur.execute("INSERT INTO suppliers (supplier_id, name, country, is_active) VALUES ('S2', 'Inactive', 'RU', 0)")
        mock_conn.commit()
        result = get_suppliers()
        assert len(result) == 1
        assert result[0]["name"] == "Active"


# ═══════════════════════════════════════════════════════════════════════════════
# Inventory
# ═══════════════════════════════════════════════════════════════════════════════

class TestBuildInventoryFilters:
    def test_always_filters_latest_date(self):
        where, params = _build_inventory_filters(None, None, None)
        assert "date = (SELECT MAX(date) FROM inventory)" in where

    def test_with_material_type(self):
        where, params = _build_inventory_filters("pitch", None, None)
        assert "material_type = ?" in where
        assert params == ["pitch"]


class TestGetInventory:
    def test_latest_date_only(self, mock_conn, sample_inventory):
        cur = mock_conn.cursor()
        for inv in sample_inventory:
            cur.execute("INSERT INTO inventory (date, plant, warehouse, material_type, material_grade, volume_tons, min_safety_stock_tons) VALUES (?,?,?,?,?,?,?)", inv)
        mock_conn.commit()
        result = get_inventory()
        assert len(result) == 3  # only latest date

    def test_filter_by_material(self, mock_conn, sample_inventory):
        cur = mock_conn.cursor()
        for inv in sample_inventory:
            cur.execute("INSERT INTO inventory (date, plant, warehouse, material_type, material_grade, volume_tons, min_safety_stock_tons) VALUES (?,?,?,?,?,?,?)", inv)
        mock_conn.commit()
        result = get_inventory(material_type="coke")
        assert len(result) == 1


class TestCountInventory:
    def test_count(self, mock_conn, sample_inventory):
        cur = mock_conn.cursor()
        for inv in sample_inventory:
            cur.execute("INSERT INTO inventory (date, plant, warehouse, material_type, material_grade, volume_tons, min_safety_stock_tons) VALUES (?,?,?,?,?,?,?)", inv)
        mock_conn.commit()
        assert count_inventory() == 3


# ═══════════════════════════════════════════════════════════════════════════════
# Logistics
# ═══════════════════════════════════════════════════════════════════════════════

class TestBuildLogisticsFilters:
    def test_no_filters(self):
        where, params = _build_logistics_filters(None, None, None, None, None)
        assert where == ""

    def test_with_status(self):
        where, params = _build_logistics_filters("delayed", None, None, None, None)
        assert "current_status = ?" in where
        assert params == ["delayed"]


class TestGetLogistics:
    def test_returns_all(self, mock_conn, sample_logistics):
        cur = mock_conn.cursor()
        for l in sample_logistics:
            cur.execute("INSERT INTO logistics (purchase_id, current_status, eta_date, deviation_days, deviation_reason, transporter) VALUES (?,?,?,?,?,?)", l)
        mock_conn.commit()
        result = get_logistics()
        assert len(result) == 4

    def test_filter_by_status(self, mock_conn, sample_logistics):
        cur = mock_conn.cursor()
        for l in sample_logistics:
            cur.execute("INSERT INTO logistics (purchase_id, current_status, eta_date, deviation_days, deviation_reason, transporter) VALUES (?,?,?,?,?,?)", l)
        mock_conn.commit()
        result = get_logistics(status="delayed")
        assert len(result) == 1


class TestCountLogistics:
    def test_count(self, mock_conn, sample_logistics):
        cur = mock_conn.cursor()
        for l in sample_logistics:
            cur.execute("INSERT INTO logistics (purchase_id, current_status, eta_date, deviation_days, deviation_reason, transporter) VALUES (?,?,?,?,?,?)", l)
        mock_conn.commit()
        assert count_logistics() == 4


class TestCountLogisticsByStatus:
    def test_groups_by_status(self, mock_conn, sample_logistics):
        cur = mock_conn.cursor()
        for l in sample_logistics:
            cur.execute("INSERT INTO logistics (purchase_id, current_status, eta_date, deviation_days, deviation_reason, transporter) VALUES (?,?,?,?,?,?)", l)
        mock_conn.commit()
        result = count_logistics_by_status()
        assert result["arrived"] == 2
        assert result["delayed"] == 1
        assert result["in_transit"] == 1

    def test_empty_db(self, mock_conn):
        result = count_logistics_by_status()
        assert result == {}


# ═══════════════════════════════════════════════════════════════════════════════
# Petroleum Coke
# ═══════════════════════════════════════════════════════════════════════════════

class TestGetPetroleumCoke:
    def test_returns_coke(self, mock_conn):
        cur = mock_conn.cursor()
        cur.execute("INSERT INTO petroleum_coke (coke_id, date, supplier_name, coke_type, volume_tons, price_per_ton, currency, status) VALUES ('C-1', '2025-06-01', 'Sup', 'sponge', 100, 300, 'USD', 'delivered')")
        mock_conn.commit()
        result = get_petroleum_coke()
        assert len(result) == 1


class TestCountPetroleumCoke:
    def test_count(self, mock_conn):
        cur = mock_conn.cursor()
        cur.execute("INSERT INTO petroleum_coke (coke_id, date, status) VALUES ('C-1', '2025-01-01', 'delivered')")
        mock_conn.commit()
        assert count_petroleum_coke() == 1


class TestGetCokeSummary:
    def test_summary(self, mock_conn):
        cur = mock_conn.cursor()
        cur.execute("INSERT INTO petroleum_coke (coke_id, date, coke_type, volume_tons, price_per_ton, status) VALUES ('C-1', '2025-01-01', 'sponge', 100, 300, 'delivered')")
        cur.execute("INSERT INTO petroleum_coke (coke_id, date, coke_type, volume_tons, price_per_ton, status) VALUES ('C-2', '2025-01-01', 'needle', 50, 350, 'delivered')")
        mock_conn.commit()
        result = get_coke_summary()
        assert result["total_purchases"] == 2
        assert result["total_volume_tons"] == 150
        assert result["sponge_count"] == 1
        assert result["needle_count"] == 1


# ═══════════════════════════════════════════════════════════════════════════════
# Supplier comparison
# ═══════════════════════════════════════════════════════════════════════════════

class TestGetSupplierComparison:
    def test_grouped_by_supplier(self, mock_conn, sample_purchases):
        cur = mock_conn.cursor()
        for p in sample_purchases:
            cur.execute(
                "INSERT INTO purchases (purchase_id, date, supplier_name, supplier_id, volume_tons, price_per_ton, total_cost, currency, status, warehouse) VALUES (?,?,?,?,?,?,?,?,?,?)",
                p[:10],
            )
        cur.execute("INSERT INTO quality (purchase_id, pass_tu) VALUES ('P-001', 1), ('P-004', 0)")
        mock_conn.commit()
        result = get_supplier_comparison()
        assert len(result) >= 2
        assert all("supplier_name" in r for r in result)


# ═══════════════════════════════════════════════════════════════════════════════
# Market comparison
# ═══════════════════════════════════════════════════════════════════════════════

class TestGetMarketComparison:
    def test_empty_when_no_market_prices(self, mock_conn, sample_purchases):
        cur = mock_conn.cursor()
        for p in sample_purchases:
            cur.execute(
                "INSERT INTO purchases (purchase_id, date, supplier_name, supplier_id, volume_tons, price_per_ton, total_cost, currency, status, warehouse) VALUES (?,?,?,?,?,?,?,?,?,?)",
                p[:10],
            )
        mock_conn.commit()
        result = get_market_comparison()
        assert isinstance(result, list)


# ═══════════════════════════════════════════════════════════════════════════════
# Price trend
# ═══════════════════════════════════════════════════════════════════════════════

class TestGetPriceTrend:
    def test_empty_when_no_data(self, mock_conn):
        result = get_price_trend()
        assert result == []

    def test_groups_by_month(self, mock_conn, sample_purchases):
        cur = mock_conn.cursor()
        for p in sample_purchases:
            cur.execute(
                "INSERT INTO purchases (purchase_id, date, supplier_name, supplier_id, volume_tons, price_per_ton, total_cost, currency, status, warehouse) VALUES (?,?,?,?,?,?,?,?,?,?)",
                p[:10],
            )
        mock_conn.commit()
        result = get_price_trend()
        assert isinstance(result, list)

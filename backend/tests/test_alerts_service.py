"""Tests for backend.services.alerts_service."""
import sqlite3
from unittest.mock import patch

import pytest

from services.alerts_service import (
    Alert,
    SEVERITY_ORDER,
    check_delivery_delays,
    check_inventory_low,
    check_price_deviations,
    get_alerts_summary,
    get_all_alerts,
)


# ── Helpers ──────────────────────────────────────────────────────────────────

SCHEMA = """
CREATE TABLE inventory (
    date TEXT, plant TEXT, warehouse TEXT, material_type TEXT,
    material_grade TEXT, volume_tons REAL, min_safety_stock_tons REAL
);
CREATE TABLE logistics (
    purchase_id TEXT, current_status TEXT, eta_date TEXT,
    deviation_days INTEGER, deviation_reason TEXT, transporter TEXT
);
CREATE TABLE purchases (
    purchase_id TEXT, date TEXT, supplier_name TEXT, supplier_id TEXT,
    volume_tons REAL, price_per_ton REAL, total_cost REAL,
    currency TEXT, status TEXT, warehouse TEXT, notes TEXT
);
CREATE TABLE market_prices (
    date TEXT, region TEXT, grade TEXT,
    price_usd_per_mt REAL, price_rub_per_ton REAL, source TEXT, basis TEXT, notes TEXT
);
"""


@pytest.fixture
def alerts_db():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    yield conn
    conn.close()


class _NoCloseProxy:
    """Wraps a sqlite3.Connection; close() is a no-op so multiple callers can share it."""
    def __init__(self, conn):
        object.__setattr__(self, "_conn", conn)

    def close(self):
        pass

    def __getattr__(self, name):
        return getattr(object.__getattribute__(self, "_conn"), name)

    def __setattr__(self, name, value):
        setattr(object.__getattribute__(self, "_conn"), name, value)


@pytest.fixture
def mock_get_connection(alerts_db):
    import services.alerts_service as mod
    mod._alert_states_initialized = False
    proxy = _NoCloseProxy(alerts_db)
    with patch("services.alerts_service.get_connection", return_value=proxy):
        yield alerts_db
    mod._alert_states_initialized = False


# ═══════════════════════════════════════════════════════════════════════════════
# Alert dataclass
# ═══════════════════════════════════════════════════════════════════════════════

class TestAlertDataclass:
    def test_alert_creation(self):
        alert = Alert(
            id="test-1", type="inventory_low", severity="critical",
            title="Test", message="Test message", created_at="2025-01-01T00:00:00",
        )
        assert alert.id == "test-1"
        assert alert.data is None

    def test_alert_with_data(self):
        alert = Alert(
            id="test-2", type="delivery_delayed", severity="warning",
            title="Delay", message="Delayed", created_at="2025-01-01",
            data={"purchase_id": "P-1"},
        )
        assert alert.data["purchase_id"] == "P-1"

    def test_severity_order(self):
        assert SEVERITY_ORDER["critical"] < SEVERITY_ORDER["warning"] < SEVERITY_ORDER["info"]


# ═══════════════════════════════════════════════════════════════════════════════
# check_inventory_low
# ═══════════════════════════════════════════════════════════════════════════════

class TestCheckInventoryLow:
    def test_no_alerts_when_above_safety(self, mock_get_connection):
        cur = mock_get_connection.cursor()
        cur.execute("INSERT INTO inventory (date, plant, warehouse, material_type, volume_tons, min_safety_stock_tons) VALUES ('2025-07-15', 'БААЗ', 'Склад-1', 'pitch', 300, 200)")
        mock_get_connection.commit()
        alerts = check_inventory_low()
        assert len(alerts) == 0

    def test_critical_when_below_50pct(self, mock_get_connection):
        cur = mock_get_connection.cursor()
        # volume=40, safety=200 → 40 < 100 (50% of 200) → critical
        cur.execute("INSERT INTO inventory (date, plant, warehouse, material_type, volume_tons, min_safety_stock_tons) VALUES ('2025-07-15', 'БААЗ', 'Склад-1', 'pitch', 40, 200)")
        mock_get_connection.commit()
        alerts = check_inventory_low()
        assert len(alerts) == 1
        assert alerts[0].severity == "critical"

    def test_warning_when_between_50_and_100pct(self, mock_get_connection):
        cur = mock_get_connection.cursor()
        # volume=120, safety=200 → 120 > 100 (50% of 200) but < 200 → warning
        cur.execute("INSERT INTO inventory (date, plant, warehouse, material_type, volume_tons, min_safety_stock_tons) VALUES ('2025-07-15', 'БААЗ', 'Склад-1', 'pitch', 120, 200)")
        mock_get_connection.commit()
        alerts = check_inventory_low()
        assert len(alerts) == 1
        assert alerts[0].severity == "warning"

    def test_ignores_old_dates(self, mock_get_connection):
        cur = mock_get_connection.cursor()
        cur.execute("INSERT INTO inventory (date, plant, warehouse, material_type, volume_tons, min_safety_stock_tons) VALUES ('2025-07-10', 'БААЗ', 'Склад-1', 'pitch', 10, 200)")
        cur.execute("INSERT INTO inventory (date, plant, warehouse, material_type, volume_tons, min_safety_stock_tons) VALUES ('2025-07-15', 'БААЗ', 'Склад-1', 'pitch', 300, 200)")
        mock_get_connection.commit()
        alerts = check_inventory_low()
        assert len(alerts) == 0  # only latest date matters

    def test_alert_fields_populated(self, mock_get_connection):
        cur = mock_get_connection.cursor()
        cur.execute("INSERT INTO inventory (date, plant, warehouse, material_type, material_grade, volume_tons, min_safety_stock_tons) VALUES ('2025-07-15', 'БААЗ', 'Склад-1', 'pitch', 'КУП-А', 50, 200)")
        mock_get_connection.commit()
        alerts = check_inventory_low()
        a = alerts[0]
        assert a.id == "inv-low-БААЗ-Склад-1"
        assert a.type == "inventory_low"
        assert a.data["deficit"] == 150
        assert a.created_at  # not empty


# ═══════════════════════════════════════════════════════════════════════════════
# check_delivery_delays
# ═══════════════════════════════════════════════════════════════════════════════

class TestCheckDeliveryDelays:
    def test_no_alerts_when_no_delays(self, mock_get_connection):
        cur = mock_get_connection.cursor()
        cur.execute("INSERT INTO purchases (purchase_id, supplier_name, volume_tons, status) VALUES ('P-1', 'Sup', 100, 'delivered')")
        cur.execute("INSERT INTO logistics (purchase_id, current_status, deviation_days) VALUES ('P-1', 'arrived', 0)")
        mock_get_connection.commit()
        alerts = check_delivery_delays()
        assert len(alerts) == 0

    def test_critical_when_over_7_days(self, mock_get_connection):
        cur = mock_get_connection.cursor()
        cur.execute("INSERT INTO purchases (purchase_id, supplier_name, volume_tons, status) VALUES ('P-1', 'Sup', 100, 'delivered')")
        cur.execute("INSERT INTO logistics (purchase_id, current_status, deviation_days, deviation_reason) VALUES ('P-1', 'delayed', 10, 'Погода')")
        mock_get_connection.commit()
        alerts = check_delivery_delays()
        assert len(alerts) == 1
        assert alerts[0].severity == "critical"

    def test_warning_when_under_7_days(self, mock_get_connection):
        cur = mock_get_connection.cursor()
        cur.execute("INSERT INTO purchases (purchase_id, supplier_name, volume_tons, status) VALUES ('P-1', 'Sup', 100, 'delivered')")
        cur.execute("INSERT INTO logistics (purchase_id, current_status, deviation_days, deviation_reason) VALUES ('P-1', 'delayed', 3, 'Пробки')")
        mock_get_connection.commit()
        alerts = check_delivery_delays()
        assert len(alerts) == 1
        assert alerts[0].severity == "warning"

    def test_in_transit_with_positive_deviation(self, mock_get_connection):
        cur = mock_get_connection.cursor()
        cur.execute("INSERT INTO purchases (purchase_id, supplier_name, volume_tons, status) VALUES ('P-1', 'Sup', 100, 'delivered')")
        cur.execute("INSERT INTO logistics (purchase_id, current_status, deviation_days) VALUES ('P-1', 'in_transit', 2)")
        mock_get_connection.commit()
        alerts = check_delivery_delays()
        assert len(alerts) == 1

    def test_alert_id_uses_purchase_id(self, mock_get_connection):
        cur = mock_get_connection.cursor()
        cur.execute("INSERT INTO purchases (purchase_id, supplier_name, volume_tons, status) VALUES ('P-42', 'Sup', 100, 'delivered')")
        cur.execute("INSERT INTO logistics (purchase_id, current_status, deviation_days, deviation_reason) VALUES ('P-42', 'delayed', 5, 'Ремонт')")
        mock_get_connection.commit()
        alerts = check_delivery_delays()
        assert alerts[0].id == "delay-P-42"


# ═══════════════════════════════════════════════════════════════════════════════
# check_price_deviations
# ═══════════════════════════════════════════════════════════════════════════════

class TestCheckPriceDeviations:
    def test_no_alerts_when_prices_match(self, mock_get_connection):
        cur = mock_get_connection.cursor()
        cur.execute("INSERT INTO purchases (purchase_id, date, supplier_name, price_per_ton, currency, status) VALUES ('P-1', '2025-06-01', 'Sup', 50000, 'RUB', 'delivered')")
        cur.execute("INSERT INTO market_prices (date, region, price_rub_per_ton) VALUES ('2025-06-01', 'Россия', 50000)")
        mock_get_connection.commit()
        alerts = check_price_deviations()
        assert len(alerts) == 0

    def test_alert_when_deviation_over_15pct(self, mock_get_connection):
        cur = mock_get_connection.cursor()
        # Our price 60000, market 50000 → 20% deviation
        cur.execute("INSERT INTO purchases (purchase_id, date, supplier_name, price_per_ton, currency, status) VALUES ('P-1', '2025-06-01', 'Sup', 60000, 'RUB', 'delivered')")
        cur.execute("INSERT INTO market_prices (date, region, price_rub_per_ton) VALUES ('2025-06-01', 'Россия', 50000)")
        mock_get_connection.commit()
        alerts = check_price_deviations()
        assert len(alerts) == 1
        assert alerts[0].severity == "warning"
        assert alerts[0].data["diff_pct"] == 20.0

    def test_no_alert_when_deviation_under_15pct(self, mock_get_connection):
        cur = mock_get_connection.cursor()
        # Our price 55000, market 50000 → 10% deviation
        cur.execute("INSERT INTO purchases (purchase_id, date, supplier_name, price_per_ton, currency, status) VALUES ('P-1', '2025-06-01', 'Sup', 55000, 'RUB', 'delivered')")
        cur.execute("INSERT INTO market_prices (date, region, price_rub_per_ton) VALUES ('2025-06-01', 'Россия', 50000)")
        mock_get_connection.commit()
        alerts = check_price_deviations()
        assert len(alerts) == 0

    def test_ignores_non_rub_purchases(self, mock_get_connection):
        cur = mock_get_connection.cursor()
        cur.execute("INSERT INTO purchases (purchase_id, date, supplier_name, price_per_ton, currency, status) VALUES ('P-1', '2025-06-01', 'Sup', 600, 'USD', 'delivered')")
        cur.execute("INSERT INTO market_prices (date, region, price_rub_per_ton) VALUES ('2025-06-01', 'Россия', 50000)")
        mock_get_connection.commit()
        alerts = check_price_deviations()
        assert len(alerts) == 0


# ═══════════════════════════════════════════════════════════════════════════════
# get_all_alerts
# ═══════════════════════════════════════════════════════════════════════════════

class TestGetAllAlerts:
    def test_sorted_by_severity(self, mock_get_connection):
        cur = mock_get_connection.cursor()
        # Add critical inventory
        cur.execute("INSERT INTO inventory (date, plant, warehouse, material_type, volume_tons, min_safety_stock_tons) VALUES ('2025-07-15', 'БААЗ', 'Склад-1', 'pitch', 40, 200)")
        # Add warning delay
        cur.execute("INSERT INTO purchases (purchase_id, supplier_name, volume_tons, status) VALUES ('P-1', 'Sup', 100, 'delivered')")
        cur.execute("INSERT INTO logistics (purchase_id, current_status, deviation_days) VALUES ('P-1', 'delayed', 3)")
        mock_get_connection.commit()
        alerts = get_all_alerts()
        # critical should come before warning
        severities = [a["severity"] for a in alerts]
        assert severities == sorted(severities, key=lambda s: SEVERITY_ORDER.get(s, 99))

    def test_returns_dicts(self, mock_get_connection):
        alerts = get_all_alerts()
        assert isinstance(alerts, list)
        # empty list is fine
        for a in alerts:
            assert isinstance(a, dict)
            assert "id" in a
            assert "severity" in a


# ═══════════════════════════════════════════════════════════════════════════════
# get_alerts_summary
# ═══════════════════════════════════════════════════════════════════════════════

class TestGetAlertsSummary:
    def test_empty_summary(self, mock_get_connection):
        result = get_alerts_summary()
        assert result == {"total": 0, "critical": 0, "warning": 0, "info": 0}

    def test_counts_by_severity(self, mock_get_connection):
        cur = mock_get_connection.cursor()
        # 1 critical (inventory very low)
        cur.execute("INSERT INTO inventory (date, plant, warehouse, material_type, volume_tons, min_safety_stock_tons) VALUES ('2025-07-15', 'БААЗ', 'Склад-1', 'pitch', 40, 200)")
        # 1 warning (delay moderate)
        cur.execute("INSERT INTO purchases (purchase_id, supplier_name, volume_tons, status) VALUES ('P-1', 'Sup', 100, 'delivered')")
        cur.execute("INSERT INTO logistics (purchase_id, current_status, deviation_days) VALUES ('P-1', 'delayed', 3)")
        mock_get_connection.commit()
        result = get_alerts_summary()
        assert result["total"] == 2
        assert result["critical"] == 1
        assert result["warning"] == 1
        assert result["info"] == 0

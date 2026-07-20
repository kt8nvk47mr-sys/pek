"""Smoke-тесты: каждый API-эндпоинт отвечает 200 (или ожидаемой ошибкой)."""
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Import app as a package module (main.py uses relative imports)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from backend.main import app

client = TestClient(app, raise_server_exceptions=False)


# ═══════════════════════════════════════════════════════════════════════════════
# Root / Health
# ═══════════════════════════════════════════════════════════════════════════════

class TestRoot:
    def test_root(self):
        r = client.get("/")
        assert r.status_code == 200
        assert "GenBI" in r.json()["message"]


# ═══════════════════════════════════════════════════════════════════════════════
# KPI / Schema
# ═══════════════════════════════════════════════════════════════════════════════

class TestKpiSchema:
    def test_kpi(self):
        r = client.get("/api/kpi")
        assert r.status_code == 200
        data = r.json()
        assert "total_purchases" in data

    def test_schema(self):
        r = client.get("/api/schema")
        assert r.status_code == 200
        assert "schema" in r.json()


# ═══════════════════════════════════════════════════════════════════════════════
# Purchases
# ═══════════════════════════════════════════════════════════════════════════════

class TestPurchases:
    def test_list(self):
        r = client.get("/api/purchases/")
        assert r.status_code == 200
        assert "items" in r.json()

    def test_list_with_filters(self):
        r = client.get("/api/purchases/", params={"status": "delivered", "page": 1, "page_size": 5})
        assert r.status_code == 200

    def test_summary(self):
        r = client.get("/api/purchases/summary")
        assert r.status_code == 200


# ═══════════════════════════════════════════════════════════════════════════════
# Quality
# ═══════════════════════════════════════════════════════════════════════════════

class TestQuality:
    def test_list(self):
        r = client.get("/api/quality/")
        assert r.status_code == 200
        data = r.json()
        assert "items" in data
        assert "total" in data
        assert isinstance(data["items"], list)


# ═══════════════════════════════════════════════════════════════════════════════
# Suppliers
# ═══════════════════════════════════════════════════════════════════════════════

class TestSuppliers:
    def test_list(self):
        r = client.get("/api/suppliers/")
        assert r.status_code == 200

    def test_comparison(self):
        r = client.get("/api/suppliers/comparison")
        assert r.status_code == 200


# ═══════════════════════════════════════════════════════════════════════════════
# Inventory
# ═══════════════════════════════════════════════════════════════════════════════

class TestInventory:
    def test_list(self):
        r = client.get("/api/inventory/")
        assert r.status_code == 200
        assert "items" in r.json()

    def test_list_with_filter(self):
        r = client.get("/api/inventory/", params={"material_type": "pitch"})
        assert r.status_code == 200


# ═══════════════════════════════════════════════════════════════════════════════
# Logistics
# ═══════════════════════════════════════════════════════════════════════════════

class TestLogistics:
    def test_list(self):
        r = client.get("/api/logistics/")
        assert r.status_code == 200
        assert "items" in r.json()

    def test_counts(self):
        r = client.get("/api/logistics/counts")
        assert r.status_code == 200
        assert isinstance(r.json(), dict)


# ═══════════════════════════════════════════════════════════════════════════════
# Analytics
# ═══════════════════════════════════════════════════════════════════════════════

class TestAnalytics:
    def test_price_trend(self):
        r = client.get("/api/analytics/price-trend")
        assert r.status_code == 200

    def test_market_comparison(self):
        r = client.get("/api/analytics/market-comparison")
        assert r.status_code == 200

    def test_supplier_comparison(self):
        r = client.get("/api/analytics/supplier-comparison")
        assert r.status_code == 200

    def test_global_flows(self):
        r = client.get("/api/analytics/global-flows")
        assert r.status_code == 200


# ═══════════════════════════════════════════════════════════════════════════════
# Coke
# ═══════════════════════════════════════════════════════════════════════════════

class TestCoke:
    def test_list(self):
        r = client.get("/api/coke/")
        assert r.status_code == 200
        assert "items" in r.json()

    def test_summary(self):
        r = client.get("/api/coke/summary")
        assert r.status_code == 200


# ═══════════════════════════════════════════════════════════════════════════════
# Budget
# ═══════════════════════════════════════════════════════════════════════════════

class TestBudget:
    def test_current_year(self):
        from datetime import date
        r = client.get("/api/budget/", params={"year": date.today().year})
        assert r.status_code == 200
        data = r.json()
        assert "details" in data


# ═══════════════════════════════════════════════════════════════════════════════
# Alerts
# ═══════════════════════════════════════════════════════════════════════════════

class TestAlerts:
    def test_list(self):
        r = client.get("/api/alerts/")
        assert r.status_code == 200

    def test_summary(self):
        r = client.get("/api/alerts/summary")
        assert r.status_code == 200
        data = r.json()
        assert "total" in data


# ═══════════════════════════════════════════════════════════════════════════════
# Forecast
# ═══════════════════════════════════════════════════════════════════════════════

class TestForecast:
    def test_pitch(self):
        r = client.get("/api/forecast/pitch")
        assert r.status_code == 200

    def test_coke(self):
        r = client.get("/api/forecast/coke")
        assert r.status_code == 200


# ═══════════════════════════════════════════════════════════════════════════════
# Pricing
# ═══════════════════════════════════════════════════════════════════════════════

class TestPricing:
    def test_formulas(self):
        r = client.get("/api/pricing/formulas")
        assert r.status_code == 200

    def test_formula_detail_missing(self):
        r = client.get("/api/pricing/formulas/nonexistent")
        # Should return 404 or empty, not 500
        assert r.status_code in (200, 404)

    def test_calculate_missing(self):
        r = client.post("/api/pricing/calculate", json={
            "contract_id": "nonexistent", "volume_tons": 100, "market_indices": {}
        })
        assert r.status_code in (200, 404, 422)


# ═══════════════════════════════════════════════════════════════════════════════
# Export
# ═══════════════════════════════════════════════════════════════════════════════

class TestExport:
    def test_purchases_csv(self):
        r = client.get("/api/export/purchases")
        assert r.status_code == 200

    def test_logistics_csv(self):
        r = client.get("/api/export/logistics")
        assert r.status_code == 200


# ═══════════════════════════════════════════════════════════════════════════════
# Digest
# ═══════════════════════════════════════════════════════════════════════════════

class TestDigest:
    def test_news(self):
        r = client.get("/api/digest/news")
        assert r.status_code == 200

    def test_market(self):
        r = client.get("/api/digest/market")
        assert r.status_code == 200


# ═══════════════════════════════════════════════════════════════════════════════
# 404
# ═══════════════════════════════════════════════════════════════════════════════

class TestNotFound:
    def test_unknown_route(self):
        r = client.get("/api/does-not-exist")
        assert r.status_code == 404

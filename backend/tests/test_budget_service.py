"""Tests for budget_service: plan vs fact, quarterly aggregation, division by zero."""
import sqlite3

import pytest

from backend.services.budget_service import get_budget_treemap, get_budget_vs_fact


@pytest.fixture
def budget_db(monkeypatch):
    """In-memory SQLite with budget_plan, purchases, petroleum_coke."""
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE budget_plan (
            year INTEGER, quarter TEXT, category TEXT, plant TEXT,
            planned_volume_tons REAL, planned_amount_rub REAL, notes TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE purchases (
            purchase_id TEXT, date TEXT, plant TEXT, supplier_name TEXT,
            material_grade TEXT, volume_tons REAL, price_per_ton REAL,
            total_cost REAL, currency TEXT, status TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE petroleum_coke (
            date TEXT, volume_tons REAL, price_per_ton REAL, status TEXT
        )
    """)

    # Budget: Q1 КУП ALL = 1000 tons / 50M rub
    cur.execute(
        "INSERT INTO budget_plan VALUES (2025, 'Q1', 'КУП-закупка', 'ALL', 1000, 50000000, 'plan')"
    )
    # Budget: Q1 кокс = 500 tons / 30M rub
    cur.execute(
        "INSERT INTO budget_plan VALUES (2025, 'Q1', 'кокс-закупка', 'ALL', 500, 30000000, 'coke plan')"
    )

    # Fact: purchases in Q1
    cur.execute(
        "INSERT INTO purchases VALUES ('P1', '2025-02-10', 'РУСАЛ', 'Supplier A', 'Г0', 800, 55000, 44000000, 'RUB', 'delivered')"
    )
    # Fact: coke in Q1
    cur.execute(
        "INSERT INTO petroleum_coke VALUES ('2025-03-15', 400, 70000, 'delivered')"
    )

    conn.commit()

    monkeypatch.setattr("backend.services.budget_service.get_connection", lambda: conn)
    yield conn
    conn.close()


class TestBudgetVsFact:
    """Plan vs fact comparison."""

    def test_returns_all_fields(self, budget_db):
        result = get_budget_vs_fact(2025)

        assert "year" in result
        assert "total_planned" in result
        assert "total_fact" in result
        assert "total_deviation" in result
        assert "total_deviation_pct" in result
        assert "quarterly_summary" in result
        assert "details" in result

    def test_details_match_budget_rows(self, budget_db):
        result = get_budget_vs_fact(2025)

        assert len(result["details"]) == 2  # 2 budget rows

    def test_fact_volume_from_purchases(self, budget_db):
        result = get_budget_vs_fact(2025)

        kup = [d for d in result["details"] if "КУП" in d["category"]][0]
        assert kup["fact_volume"] == 800.0

    def test_fact_amount_from_coke(self, budget_db):
        result = get_budget_vs_fact(2025)

        coke = [d for d in result["details"] if "кокс" in d["category"]][0]
        assert coke["fact_amount"] == 28000000.0  # 400 * 70000

    def test_deviation_calculation(self, budget_db):
        result = get_budget_vs_fact(2025)

        kup = [d for d in result["details"] if "КУП" in d["category"]][0]
        expected_dev = kup["fact_volume"] - kup["planned_volume"]
        assert kup["volume_deviation"] == expected_dev

    def test_quarterly_summary_present(self, budget_db):
        result = get_budget_vs_fact(2025)

        qs = result["quarterly_summary"]
        assert len(qs) >= 1
        q1 = [s for s in qs if s["quarter"] == "Q1"][0]
        assert q1["planned"] > 0


class TestBudgetDivisionByZero:
    """Edge case: zero planned amount."""

    def test_zero_planned_amount_no_crash(self, monkeypatch):
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        cur.execute("""
            CREATE TABLE budget_plan (
                year INTEGER, quarter TEXT, category TEXT, plant TEXT,
                planned_volume_tons REAL, planned_amount_rub REAL, notes TEXT
            )
        """)
        cur.execute("""
            CREATE TABLE purchases (
                purchase_id TEXT, date TEXT, plant TEXT, supplier_name TEXT,
                material_grade TEXT, volume_tons REAL, price_per_ton REAL,
                total_cost REAL, currency TEXT, status TEXT
            )
        """)
        cur.execute("""
            CREATE TABLE petroleum_coke (
                date TEXT, volume_tons REAL, price_per_ton REAL, status TEXT
            )
        """)

        # Zero planned amount
        cur.execute(
            "INSERT INTO budget_plan VALUES (2025, 'Q1', 'КУП-закупка', 'ALL', 0, 0, 'zero')"
        )
        conn.commit()

        monkeypatch.setattr("backend.services.budget_service.get_connection", lambda: conn)

        result = get_budget_vs_fact(2025)

        # Should not crash; deviation_pct should be 0
        assert result["details"][0]["amount_deviation_pct"] == 0

        conn.close()


class TestBudgetTreemap:
    """Treemap aggregation."""

    def test_treemap_returns_list(self, budget_db):
        result = get_budget_treemap(2025)

        assert isinstance(result, list)
        assert len(result) >= 1

    def test_treemap_has_required_fields(self, budget_db):
        result = get_budget_treemap(2025)

        for item in result:
            assert "name" in item
            assert "category" in item
            assert "plant" in item
            assert "size" in item
            assert "fact" in item

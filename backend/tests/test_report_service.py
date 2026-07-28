"""Tests for report_service: PDF generation, report types."""
import os
import sqlite3
import tempfile

import pytest

from backend.services.report_service import (
    REPORT_GENERATORS,
    generate_pdf_report,
    generate_procurement_report,
    generate_quality_report,
    generate_report,
)


# ---------------------------------------------------------------------------
# generate_pdf_report
# ---------------------------------------------------------------------------


class TestGeneratePdfReport:
    """PDF generation from data dict."""

    def test_creates_file(self, tmp_path):
        data = {"Метрика": {"Объём": 1000, "Стоимость": 50000}}
        out = str(tmp_path / "report.pdf")

        result = generate_pdf_report(data, "Тестовый отчёт", out)

        assert result == out
        assert os.path.exists(out)
        assert os.path.getsize(out) > 0

    def test_with_list_of_dicts(self, tmp_path):
        data = {
            "Таблица": [
                {"a": 1, "b": 2},
                {"a": 3, "b": 4},
            ]
        }
        out = str(tmp_path / "report.pdf")

        result = generate_pdf_report(data, "Таблица", out)

        assert os.path.exists(out)

    def test_with_scalar_values(self, tmp_path):
        data = {"Статус": "OK", "Количество": 42}
        out = str(tmp_path / "report.pdf")

        result = generate_pdf_report(data, "Скаляры", out)

        assert os.path.exists(out)

    def test_empty_data(self, tmp_path):
        data = {}
        out = str(tmp_path / "report.pdf")

        result = generate_pdf_report(data, "Пустой", out)

        assert os.path.exists(out)


# ---------------------------------------------------------------------------
# generate_report dispatch
# ---------------------------------------------------------------------------


class TestGenerateReport:
    """Report type dispatch."""

    def test_unknown_type_raises(self):
        with pytest.raises(ValueError, match="Unknown report type"):
            generate_report("nonexistent")

    def test_known_types_in_registry(self):
        assert "kpi" in REPORT_GENERATORS
        assert "procurement" in REPORT_GENERATORS
        assert "quality" in REPORT_GENERATORS


# ---------------------------------------------------------------------------
# generate_procurement_report
# ---------------------------------------------------------------------------


class TestProcurementReport:
    """Procurement report with mocked DB."""

    def test_returns_expected_structure(self, monkeypatch):
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        conn.execute("""
            CREATE TABLE purchases (
                purchase_id TEXT, date TEXT, plant TEXT, supplier_name TEXT,
                material_grade TEXT, volume_tons REAL, price_per_ton REAL,
                total_cost REAL, currency TEXT, status TEXT
            )
        """)
        conn.execute(
            "INSERT INTO purchases VALUES ('P1', '2025-03-10', 'РУСАЛ', 'Sup', 'Г0', 100, 50000, 5000000, 'RUB', 'delivered')"
        )
        conn.commit()

        from contextlib import contextmanager

        @contextmanager
        def mock_get_conn():
            yield conn

        monkeypatch.setattr("backend.services.db.get_conn", mock_get_conn)

        result = generate_procurement_report()

        assert result["type"] == "procurement"
        assert result["title"] == "Отчёт по закупкам"
        assert "generated_at" in result
        assert result["summary"]["total_purchases"] == 1
        assert result["summary"]["total_volume_tons"] == 100.0
        assert result["summary"]["total_cost_rub"] == 5000000.0

        conn.close()

    def test_with_date_filter(self, monkeypatch):
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        conn.execute("""
            CREATE TABLE purchases (
                purchase_id TEXT, date TEXT, plant TEXT, supplier_name TEXT,
                material_grade TEXT, volume_tons REAL, price_per_ton REAL,
                total_cost REAL, currency TEXT, status TEXT
            )
        """)
        conn.execute(
            "INSERT INTO purchases VALUES ('P1', '2025-01-15', 'РУСАЛ', 'Sup', 'Г0', 100, 50000, 5000000, 'RUB', 'delivered')"
        )
        conn.execute(
            "INSERT INTO purchases VALUES ('P2', '2025-06-15', 'РУСАЛ', 'Sup', 'Г0', 200, 60000, 12000000, 'RUB', 'delivered')"
        )
        conn.commit()

        from contextlib import contextmanager

        @contextmanager
        def mock_get_conn():
            yield conn

        monkeypatch.setattr("backend.services.db.get_conn", mock_get_conn)

        result = generate_procurement_report(date_from="2025-03-01")

        assert result["summary"]["total_purchases"] == 1
        assert result["summary"]["total_volume_tons"] == 200.0

        conn.close()

    def test_empty_db(self, monkeypatch):
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        conn.execute("""
            CREATE TABLE purchases (
                purchase_id TEXT, date TEXT, plant TEXT, supplier_name TEXT,
                material_grade TEXT, volume_tons REAL, price_per_ton REAL,
                total_cost REAL, currency TEXT, status TEXT
            )
        """)

        from contextlib import contextmanager

        @contextmanager
        def mock_get_conn():
            yield conn

        monkeypatch.setattr("backend.services.db.get_conn", mock_get_conn)

        result = generate_procurement_report()

        assert result["summary"]["total_purchases"] == 0
        assert result["summary"]["avg_price_per_ton"] == 0

        conn.close()


# ---------------------------------------------------------------------------
# generate_quality_report
# ---------------------------------------------------------------------------


class TestQualityReport:
    """Quality report with mocked DB."""

    def test_returns_expected_structure(self, monkeypatch):
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        conn.execute("""
            CREATE TABLE quality (
                analysis_id TEXT, purchase_id TEXT, analysis_date TEXT,
                sulfur_content REAL, ash_content REAL, pass_tu INTEGER
            )
        """)
        conn.execute("""
            CREATE TABLE purchases (
                purchase_id TEXT, date TEXT, plant TEXT, supplier_name TEXT,
                material_grade TEXT, volume_tons REAL, price_per_ton REAL,
                total_cost REAL, currency TEXT, status TEXT
            )
        """)
        conn.execute(
            "INSERT INTO purchases VALUES ('P1', '2025-03-10', 'РУСАЛ', 'Sup', 'Г0', 100, 50000, 5000000, 'RUB', 'delivered')"
        )
        conn.execute(
            "INSERT INTO quality VALUES ('Q1', 'P1', '2025-03-12', 2.5, 0.5, 1)"
        )
        conn.execute(
            "INSERT INTO quality VALUES ('Q2', 'P1', '2025-03-15', 5.0, 1.5, 0)"
        )
        conn.commit()

        from contextlib import contextmanager

        @contextmanager
        def mock_get_conn():
            yield conn

        monkeypatch.setattr("backend.services.db.get_conn", mock_get_conn)

        result = generate_quality_report()

        assert result["type"] == "quality"
        assert result["summary"]["total_analyses"] == 2
        assert result["summary"]["passed_tu"] == 1
        assert result["summary"]["failed_tu"] == 1
        assert result["summary"]["pass_rate_pct"] == 50.0

        conn.close()

    def test_empty_quality_table(self, monkeypatch):
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        conn.execute("""
            CREATE TABLE quality (
                analysis_id TEXT, purchase_id TEXT, analysis_date TEXT,
                sulfur_content REAL, ash_content REAL, pass_tu INTEGER
            )
        """)
        conn.execute("""
            CREATE TABLE purchases (
                purchase_id TEXT, date TEXT, plant TEXT, supplier_name TEXT,
                material_grade TEXT, volume_tons REAL, price_per_ton REAL,
                total_cost REAL, currency TEXT, status TEXT
            )
        """)

        from contextlib import contextmanager

        @contextmanager
        def mock_get_conn():
            yield conn

        monkeypatch.setattr("backend.services.db.get_conn", mock_get_conn)

        result = generate_quality_report()

        assert result["summary"]["total_analyses"] == 0
        assert result["summary"]["pass_rate_pct"] == 0

        conn.close()

"""Tests for forecast_service: Holt's linear trend, validation, edge cases."""
import sqlite3

import pandas as pd
import pytest

from backend.services.forecast_service import (
    ForecastResult,
    _holt_linear,
    _make_forecast,
    _monthly_avg,
    _validate_where,
)


# ---------------------------------------------------------------------------
# _validate_where
# ---------------------------------------------------------------------------


class TestValidateWhere:
    """Where-clause whitelist validation."""

    def test_passthrough_1eq1(self):
        _validate_where("1=1")

    def test_simple_equality(self):
        _validate_where("status = 'delivered'")

    def test_multiple_and(self):
        _validate_where("status = 'delivered' AND currency = 'RUB'")

    def test_rejects_or_injection(self):
        with pytest.raises(ValueError, match="Invalid where"):
            _validate_where("status = 'delivered' OR 1=1")

    def test_rejects_semicolon(self):
        with pytest.raises(ValueError, match="Invalid where"):
            _validate_where("status = 'delivered'; DROP TABLE purchases")

    def test_rejects_unquoted_value(self):
        with pytest.raises(ValueError, match="Invalid where"):
            _validate_where("id = 1")


# ---------------------------------------------------------------------------
# _holt_linear
# ---------------------------------------------------------------------------


class TestHoltLinear:
    """Holt's linear trend smoothing."""

    def test_enough_data_returns_forecast(self):
        series = pd.Series([100.0, 110.0, 120.0, 130.0, 140.0])
        result = _holt_linear(series, steps=3, alpha=0.3)

        assert len(result) == 3
        assert "forecast" in result.columns
        assert "lower" in result.columns
        assert "upper" in result.columns

    def test_forecast_values_trending_up(self):
        series = pd.Series([100.0, 110.0, 120.0, 130.0, 140.0])
        result = _holt_linear(series, steps=3, alpha=0.3)

        # With upward trend, forecasts should be > last historical value
        for _, row in result.iterrows():
            assert row["forecast"] > 140.0

    def test_short_data_falls_back_to_mean(self):
        """< 3 points uses mean extrapolation."""
        series = pd.Series([100.0, 200.0])
        result = _holt_linear(series, steps=2, alpha=0.3)

        assert len(result) == 2
        # Mean of [100, 200] = 150
        assert result.iloc[0]["forecast"] == pytest.approx(150.0)

    def test_single_point_extrapolates_constant(self):
        series = pd.Series([500.0])
        result = _holt_linear(series, steps=3, alpha=0.3)

        assert len(result) == 3
        for _, row in result.iterrows():
            assert row["forecast"] == pytest.approx(500.0)

    def test_confidence_interval_widens(self):
        series = pd.Series([100.0, 110.0, 120.0, 130.0, 140.0])
        result = _holt_linear(series, steps=6, alpha=0.3)

        # CI should widen with horizon
        widths = [row["upper"] - row["lower"] for _, row in result.iterrows()]
        assert widths[-1] > widths[0]

    def test_constant_series_flat_forecast(self):
        series = pd.Series([100.0] * 10)
        result = _holt_linear(series, steps=3, alpha=0.3)

        for _, row in result.iterrows():
            assert row["forecast"] == pytest.approx(100.0, abs=1.0)


# ---------------------------------------------------------------------------
# _make_forecast
# ---------------------------------------------------------------------------


class TestMakeForecast:
    """_make_forecast with DataFrame input."""

    def test_empty_df_returns_no_data(self):
        df = pd.DataFrame(columns=["month", "avg_price"])
        result = _make_forecast(df, "Test", 6)

        assert result.series_name == "Test"
        assert result.historical == []
        assert result.forecast == []
        assert result.method == "Нет данных"

    def test_normal_data_returns_forecast(self):
        df = pd.DataFrame({
            "month": ["2025-01", "2025-02", "2025-03", "2025-04", "2025-05"],
            "avg_price": [100.0, 110.0, 120.0, 130.0, 140.0],
        })
        result = _make_forecast(df, "Цена", 3)

        assert len(result.historical) == 5
        assert len(result.forecast) == 3
        assert result.method == "Holt's linear smoothing"
        assert result.alpha == 0.3

    def test_forecast_months_are_sequential(self):
        df = pd.DataFrame({
            "month": ["2025-01", "2025-02", "2025-03"],
            "avg_price": [100.0, 110.0, 120.0],
        })
        result = _make_forecast(df, "Test", 3)

        months = [f["month"] for f in result.forecast]
        assert months == ["2025-04", "2025-05", "2025-06"]


# ---------------------------------------------------------------------------
# _monthly_avg (with mocked DB)
# ---------------------------------------------------------------------------


class TestMonthlyAvg:
    """Monthly aggregation from SQLite."""

    def test_rejects_unknown_table(self):
        with pytest.raises(ValueError, match="Table not allowed"):
            _monthly_avg("evil_table", "price_per_ton")

    def test_rejects_unknown_date_col(self):
        with pytest.raises(ValueError, match="Date column not allowed"):
            _monthly_avg("purchases", "price_per_ton", date_col="evil_col")

    def test_rejects_unknown_price_col(self):
        with pytest.raises(ValueError, match="Price column not allowed"):
            _monthly_avg("purchases", "evil_col")

    def test_aggregation(self, monkeypatch):
        conn = sqlite3.connect(":memory:")
        conn.execute("""
            CREATE TABLE purchases (
                date TEXT, price_per_ton REAL, status TEXT, currency TEXT
            )
        """)
        conn.execute("INSERT INTO purchases VALUES ('2025-01-15', 100, 'delivered', 'RUB')")
        conn.execute("INSERT INTO purchases VALUES ('2025-01-20', 200, 'delivered', 'RUB')")
        conn.execute("INSERT INTO purchases VALUES ('2025-02-10', 300, 'delivered', 'RUB')")
        conn.commit()

        monkeypatch.setattr("backend.services.forecast_service.get_connection", lambda: conn)

        df = _monthly_avg("purchases", "price_per_ton", where="status = 'delivered'")

        assert len(df) == 2
        assert df.iloc[0]["month"] == "2025-01"
        assert df.iloc[0]["avg_price"] == pytest.approx(150.0)
        assert df.iloc[1]["month"] == "2025-02"
        assert df.iloc[1]["avg_price"] == pytest.approx(300.0)

        conn.close()

"""Forecasting service: прогноз цен на пек и кокс.

Использует экспоненциальное сглаживание (Holt-Winters) на месячных агрегатах.
Без внешних ML-зависимостей — только pandas + sqlite3.
"""
import re
from dataclasses import dataclass

import pandas as pd

from .db import get_connection

_ALLOWED_TABLES = frozenset({"purchases", "petroleum_coke", "market_prices"})
_ALLOWED_DATE_COLS = frozenset({"date"})
_ALLOWED_PRICE_COLS = frozenset({"price_per_ton", "price_rub_per_ton"})


def _validate_where(where: str) -> None:
    """Validate where clause — only allow simple equality conditions joined by AND."""
    if where == "1=1":
        return
    parts = [p.strip() for p in where.split(" AND ")]
    for part in parts:
        if not re.match(r"^\w+\s*=\s*'[^']*'$", part):
            raise ValueError(f"Invalid where clause: {part}")


@dataclass
class ForecastResult:
    series_name: str
    historical: list[dict]
    forecast: list[dict]
    method: str
    alpha: float


def _monthly_avg(table: str, price_col: str, date_col: str = "date",
                 where: str = "1=1") -> pd.DataFrame:
    """Агрегировать среднемесячные цены."""
    if table not in _ALLOWED_TABLES:
        raise ValueError(f"Table not allowed: {table}")
    if date_col not in _ALLOWED_DATE_COLS:
        raise ValueError(f"Date column not allowed: {date_col}")
    if price_col not in _ALLOWED_PRICE_COLS:
        raise ValueError(f"Price column not allowed: {price_col}")
    _validate_where(where)
    conn = get_connection()
    try:
        df = pd.read_sql(
            f"""SELECT strftime('%Y-%m', {date_col}) AS month,
                       AVG({price_col}) AS avg_price
                FROM {table}
                WHERE {where}
                GROUP BY month
                ORDER BY month""",
            conn,
        )
    finally:
        conn.close()
    return df


def _holt_linear(series: pd.Series, steps: int = 6, alpha: float = 0.3) -> pd.DataFrame:
    """Holt's linear trend method (экспоненциальное сглаживание с трендом).

    Простая реализация без statsmodels.
    """
    if len(series) < 3:
        # Недостаточно данных — экстраполируем средним
        mean = series.mean()
        return pd.DataFrame({
            "month_idx": list(range(len(series), len(series) + steps)),
            "forecast": [mean] * steps,
            "lower": [mean * 0.9] * steps,
            "upper": [mean * 1.1] * steps,
        })

    # Инициализация
    level = series.iloc[0]
    trend = series.iloc[1] - series.iloc[0]

    # Slevel и Strend
    s_level = [level]
    s_trend = [trend]

    for i in range(1, len(series)):
        val = series.iloc[i]
        prev_level = s_level[-1]
        prev_trend = s_trend[-1]

        new_level = alpha * val + (1 - alpha) * (prev_level + prev_trend)
        new_trend = alpha * (new_level - prev_level) + (1 - alpha) * prev_trend

        s_level.append(new_level)
        s_trend.append(new_trend)

    # Прогноз
    last_level = s_level[-1]
    last_trend = s_trend[-1]

    # Остатки для confidence interval
    residuals = []
    for i in range(len(series)):
        fitted = s_level[i] + s_trend[i] if i > 0 else s_level[0]
        residuals.append(series.iloc[i] - fitted)
    residual_std = pd.Series(residuals).std() if len(residuals) > 1 else abs(series.mean()) * 0.05

    forecasts = []
    for h in range(1, steps + 1):
        point = last_level + last_trend * h
        ci = 1.96 * residual_std * (h ** 0.5)
        forecasts.append({
            "forecast": round(point, 0),
            "lower": round(point - ci, 0),
            "upper": round(point + ci, 0),
        })

    return pd.DataFrame(forecasts)


def forecast_pitch(months: int = 6) -> ForecastResult:
    """Прогноз средней цены на пек (RUB/т)."""
    df = _monthly_avg("purchases", "price_per_ton", where="status = 'delivered' AND currency = 'RUB'")
    return _make_forecast(df, "Цена на пек (₽/т)", months)


def forecast_coke(months: int = 6) -> ForecastResult:
    """Прогноз средней цены на нефтяной кокс (USD/т)."""
    df = _monthly_avg("petroleum_coke", "price_per_ton", where="status = 'delivered'")
    return _make_forecast(df, "Цена на кокс ($/т)", months)


def forecast_market(months: int = 6) -> ForecastResult:
    """Прогноз рыночной цены на пек (RUB/т)."""
    df = _monthly_avg("market_prices", "price_rub_per_ton", where="region = 'Россия'")
    return _make_forecast(df, "Рыночная цена пека (₽/т)", months)


def _make_forecast(df: pd.DataFrame, series_name: str, months: int) -> ForecastResult:
    """Общий метод прогноза."""
    if df.empty:
        return ForecastResult(
            series_name=series_name,
            historical=[], forecast=[], method="Нет данных", alpha=0,
        )

    values = df["avg_price"].astype(float)
    forecast_df = _holt_linear(values, steps=months)

    # Определяем следующие месяцы
    last_month = df["month"].iloc[-1]
    last_dt = pd.to_datetime(last_month + "-01")
    future_months = []
    for i in range(1, months + 1):
        next_dt = last_dt + pd.DateOffset(months=i)
        future_months.append(next_dt.strftime("%Y-%m"))

    historical = [{"month": row["month"], "value": int(round(row["avg_price"], 0))}
                  for _, row in df.iterrows()]

    forecast = []
    for i, m in enumerate(future_months):
        forecast.append({
            "month": m,
            "value": int(round(float(forecast_df.iloc[i]["forecast"]), 0)),
            "lower": int(round(float(forecast_df.iloc[i]["lower"]), 0)),
            "upper": int(round(float(forecast_df.iloc[i]["upper"]), 0)),
        })

    return ForecastResult(
        series_name=series_name,
        historical=historical,
        forecast=forecast,
        method="Holt's linear smoothing",
        alpha=0.3,
    )

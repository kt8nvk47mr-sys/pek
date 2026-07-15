"""Forecast router: прогноз цен на сырьё."""
from fastapi import APIRouter, Query

from ..services.forecast_service import forecast_pitch, forecast_coke, forecast_market

router = APIRouter()


@router.get("/pitch")
def get_pitch_forecast(months: int = Query(6, ge=1, le=24)):
    """Прогноз цены на пек на N месяцев."""
    result = forecast_pitch(months)
    return {
        "series_name": result.series_name,
        "method": result.method,
        "alpha": result.alpha,
        "historical": result.historical,
        "forecast": result.forecast,
    }


@router.get("/coke")
def get_coke_forecast(months: int = Query(6, ge=1, le=24)):
    """Прогноз цены на нефтяной кокс на N месяцев."""
    result = forecast_coke(months)
    return {
        "series_name": result.series_name,
        "method": result.method,
        "alpha": result.alpha,
        "historical": result.historical,
        "forecast": result.forecast,
    }


@router.get("/market")
def get_market_forecast(months: int = Query(6, ge=1, le=24)):
    """Прогноз рыночной цены на пек на N месяцев."""
    result = forecast_market(months)
    return {
        "series_name": result.series_name,
        "method": result.method,
        "alpha": result.alpha,
        "historical": result.historical,
        "forecast": result.forecast,
    }

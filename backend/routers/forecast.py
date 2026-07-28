"""Forecast router: прогноз цен на сырьё."""
from fastapi import APIRouter, Depends, Query

from ..routers.auth import current_user_if_required
from ..services.forecast_service import forecast_pitch, forecast_coke, forecast_market, ForecastResult

router = APIRouter(dependencies=[Depends(current_user_if_required)])


def _forecast_response(result: ForecastResult) -> dict:
    return {
        "series_name": result.series_name,
        "method": result.method,
        "alpha": result.alpha,
        "historical": result.historical,
        "forecast": result.forecast,
    }


@router.get("/pitch")
def get_pitch_forecast(months: int = Query(6, ge=1, le=24)):
    """Прогноз цены на пек на N месяцев."""
    return _forecast_response(forecast_pitch(months))


@router.get("/coke")
def get_coke_forecast(months: int = Query(6, ge=1, le=24)):
    """Прогноз цены на нефтяной кокс на N месяцев."""
    return _forecast_response(forecast_coke(months))


@router.get("/market")
def get_market_forecast(months: int = Query(6, ge=1, le=24)):
    """Прогноз рыночной цены на пек на N месяцев."""
    return _forecast_response(forecast_market(months))

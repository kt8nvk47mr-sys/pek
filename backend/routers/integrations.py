"""Integration endpoints."""
import os

from fastapi import APIRouter

router = APIRouter()


@router.get("/erp/sync")
def sync_from_1c():
    from backend.integrations.erp_1c import get_erp_client

    client = get_erp_client()
    result = client.sync_to_database()
    return result


@router.get("/erp/status")
def erp_status():
    from backend.integrations.erp_1c import get_erp_client

    client = get_erp_client()
    return {
        "configured": bool(client.api_key),
        "base_url": client.base_url,
    }


@router.get("/mes/sync")
def sync_from_mes():
    from backend.integrations.mes_scada import get_mes_client

    client = get_mes_client()
    return client.sync_to_database()


@router.get("/mes/status")
def mes_status():
    from backend.integrations.mes_scada import get_mes_client

    client = get_mes_client()
    return {
        "configured": bool(os.getenv("MES_API_KEY")),
        "base_url": client.base_url,
    }

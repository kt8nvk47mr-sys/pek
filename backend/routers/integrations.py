"""Integration endpoints."""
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

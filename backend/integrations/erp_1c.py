"""1C ERP integration adapter."""
import os
import sqlite3
from typing import Optional

import requests


class ERP1CClient:
    """Client for 1C:Enterprise REST API."""

    def __init__(self):
        self.base_url = os.getenv("ERP_API_URL", "http://localhost/erp/api")
        self.api_key = os.getenv("ERP_API_KEY", "")
        self.session = requests.Session()
        if self.api_key:
            self.session.headers["Authorization"] = f"Bearer {self.api_key}"

    def _get(self, endpoint: str, params: dict | None = None) -> Optional[dict]:
        try:
            resp = self.session.get(
                f"{self.base_url}{endpoint}", params=params, timeout=30
            )
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            print(f"1C API error: {e}")
            return None

    def get_purchases(
        self, date_from: str | None = None, date_to: str | None = None
    ) -> list[dict]:
        """Fetch purchases from 1C."""
        params: dict[str, str] = {}
        if date_from:
            params["dateFrom"] = date_from
        if date_to:
            params["dateTo"] = date_to
        data = self._get("/purchases", params=params or None)
        return data if isinstance(data, list) else []

    def get_contracts(self) -> list[dict]:
        """Fetch contracts from 1C."""
        data = self._get("/contracts")
        return data if isinstance(data, list) else []

    def sync_to_database(self, db_path: str = "pitch_bi.db") -> dict:
        """Sync data from 1C to local SQLite."""
        from .services.db import DB_PATH

        target = db_path or str(DB_PATH)

        purchases = self.get_purchases()
        contracts = self.get_contracts()

        conn = sqlite3.connect(target)
        cursor = conn.cursor()

        synced_purchases = 0
        for p in purchases:
            try:
                cursor.execute(
                    """
                    INSERT OR IGNORE INTO purchases
                        (date, supplier_id, material_grade, volume_tons, price_per_ton, total_cost)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        p.get("date"),
                        p.get("supplier_id"),
                        p.get("material"),
                        p.get("volume"),
                        p.get("price"),
                        p.get("total"),
                    ),
                )
                synced_purchases += cursor.rowcount
            except Exception as e:
                print(f"Error syncing purchase: {e}")

        conn.commit()
        conn.close()

        return {
            "purchases_synced": synced_purchases,
            "contracts_fetched": len(contracts),
        }


def get_erp_client() -> ERP1CClient:
    return ERP1CClient()

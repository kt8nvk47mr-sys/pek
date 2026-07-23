"""MES/SCADA integration adapter."""
import os
import requests
from typing import Optional


class MESClient:
    def __init__(self):
        self.base_url = os.getenv("MES_API_URL", "http://localhost/mes/api")
        self.api_key = os.getenv("MES_API_KEY", "")
        self.session = requests.Session()
        if self.api_key:
            self.session.headers["Authorization"] = f"Bearer {self.api_key}"

    def _get(self, endpoint: str) -> Optional[dict]:
        try:
            resp = self.session.get(f"{self.base_url}{endpoint}", timeout=30)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            print(f"MES API error: {e}")
            return None

    def get_production_log(self, date_from: str = None, date_to: str = None) -> list[dict]:
        data = self._get("/production")
        return data if isinstance(data, list) else []

    def get_energy_consumption(self, month: str = None) -> list[dict]:
        data = self._get("/energy")
        return data if isinstance(data, list) else []

    def sync_to_database(self, db_path: str = "pitch_bi.db") -> dict:
        import sqlite3

        production = self.get_production_log()
        energy = self.get_energy_consumption()

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        synced_energy = 0
        for e in energy:
            try:
                cursor.execute(
                    """
                    INSERT OR IGNORE INTO energy_consumption
                        (plant_id, month, electricity_mwh, gas_m3, fuel_tons,
                         production_volume, intensity_kwh_per_ton)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        e.get("plant_id"),
                        e.get("month"),
                        e.get("electricity"),
                        e.get("gas"),
                        e.get("fuel"),
                        e.get("production"),
                        e.get("intensity"),
                    ),
                )
                synced_energy += cursor.rowcount
            except Exception as ex:
                print(f"Error syncing energy: {ex}")

        conn.commit()
        conn.close()

        return {
            "production_records": len(production),
            "energy_synced": synced_energy,
        }


def get_mes_client() -> MESClient:
    return MESClient()

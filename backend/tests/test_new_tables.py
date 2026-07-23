"""Tests for new material tables and digital twin tables."""
import sqlite3
from pathlib import Path

import pytest

DB_PATH = Path(__file__).resolve().parent.parent.parent / "pitch_bi.db"


@pytest.fixture
def db():
    conn = sqlite3.connect(str(DB_PATH))
    yield conn
    conn.close()


def _table_names(conn):
    return [r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()]


# ═══════════════════════════════════════════════════════════════════════════════
# New material tables
# ═══════════════════════════════════════════════════════════════════════════════

class TestNewMaterialTables:
    def test_bauxite_exists(self, db):
        assert 'bauxite' in _table_names(db)

    def test_alumina_exists(self, db):
        assert 'alumina' in _table_names(db)

    def test_anodes_exists(self, db):
        assert 'anodes' in _table_names(db)

    def test_bauxite_has_data(self, db):
        assert db.execute("SELECT COUNT(*) FROM bauxite").fetchone()[0] > 0

    def test_alumina_has_data(self, db):
        assert db.execute("SELECT COUNT(*) FROM alumina").fetchone()[0] > 0

    def test_energy_tables_exist(self, db):
        tables = _table_names(db)
        for t in ['oil_products', 'coal', 'gas_contracts', 'energy_contracts', 'energy_consumption']:
            assert t in tables


# ═══════════════════════════════════════════════════════════════════════════════
# Digital twin tables
# ═══════════════════════════════════════════════════════════════════════════════

class TestDigitalTwinTables:
    def test_digital_twin_tables_exist(self, db):
        tables = _table_names(db)
        for t in ['opponents', 'negotiations', 'audio_recordings', 'transcripts',
                  'opponent_profiles', 'negotiation_strategies', 'simulation_sessions']:
            assert t in tables


# ═══════════════════════════════════════════════════════════════════════════════
# Existing table changes
# ═══════════════════════════════════════════════════════════════════════════════

class TestExistingTableChanges:
    def test_market_prices_backfill(self, db):
        count = db.execute("SELECT COUNT(*) FROM market_prices").fetchone()[0]
        assert count > 0

    def test_suppliers_has_category(self, db):
        columns = [d[1] for d in db.execute("PRAGMA table_info(suppliers)").fetchall()]
        assert 'category' in columns

    def test_purchases_has_material_category(self, db):
        columns = [d[1] for d in db.execute("PRAGMA table_info(purchases)").fetchall()]
        assert 'material_category' in columns

"""Общий модуль для подключения к БД."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).parent.parent.parent / "pitch_bi.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


@contextmanager
def get_conn():
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()


def row_to_dict(cursor: sqlite3.Cursor, row) -> dict:
    """Convert a sqlite3 row to a dict using cursor.description column names."""
    cols = [desc[0] for desc in cursor.description]
    return dict(zip(cols, row))

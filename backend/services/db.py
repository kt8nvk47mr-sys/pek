"""Общий модуль для подключения к БД."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent.parent / "pitch_bi.db"


def get_connection() -> sqlite3.Connection:
    return sqlite3.connect(str(DB_PATH), check_same_thread=False)

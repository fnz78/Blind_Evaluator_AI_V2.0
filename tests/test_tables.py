# tests/test_tables.py
import sqlite3
import pytest
import os
from backend.db.database import db_path

def test_sqlite_tables():
    """Verify that the SQLite database has tables initialized"""
    assert os.path.exists(db_path)
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [t[0] for t in cursor.fetchall()]
        assert len(tables) > 0
    finally:
        conn.close()
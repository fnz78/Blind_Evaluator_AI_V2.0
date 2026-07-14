# tests/test_db_connection.py
import os
import pytest
from backend.db.database import DATABASE_URL, engine, SessionLocal

def test_database_connection():
    """Verify that SQLite database URL is configured and session can be opened"""
    assert DATABASE_URL.startswith("sqlite://")
    
    db_path = DATABASE_URL.replace("sqlite:///", "")
    assert db_path != ""
    
    # Check session connectivity
    db = SessionLocal()
    try:
        # Try a simple select to verify engine/connection works
        from sqlalchemy import text
        res = db.execute(text("SELECT 1")).scalar()
        assert res == 1
    finally:
        db.close()
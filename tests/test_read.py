# tests/test_read.py
import pytest
from backend.db.database import SessionLocal
from backend.db.models import Student

def test_read_students():
    """Verify that we can query students table successfully"""
    db = SessionLocal()
    try:
        students = db.query(Student).all()
        assert isinstance(students, list)
    finally:
        db.close()
"""
init_db.py — One-Time Database Table Creator
------------------------------------------------------------------------------
Purpose: Creates all SQLite tables defined in `backend/db/models.py`
         (students, evaluations, sessions, final_results, revaluation_audit)
         inside `data/blind_evaluator.db`.

Used by: Run manually from the terminal when setting up a fresh database:
             python -m backend.db.init_db
         (Not imported by the running server.)
"""

from backend.db.database import engine
from backend.db.models import Base

def create_tables():
    """Create all missing database tables using the SQLAlchemy engine."""
    Base.metadata.create_all(bind=engine)
    print("Database Created Successfully")

# Runs immediately when this script is executed directly
create_tables()
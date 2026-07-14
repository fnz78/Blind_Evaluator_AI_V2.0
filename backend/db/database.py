# backend/db/database.py
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base

# ============================================
# Database Configuration
# ============================================

# Get the project root directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Database path - now in data folder
db_path = os.path.join(BASE_DIR, "data", "blind_evaluator.db")
DATABASE_URL = f"sqlite:///{db_path}"

# Optional: Print for debugging
print(f" Database URL: {DATABASE_URL}")
print(f" Database exists: {os.path.exists(db_path)}")

# Create engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False, "timeout": 30}
)

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for models
Base = declarative_base()
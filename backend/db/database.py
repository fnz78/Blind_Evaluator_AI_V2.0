# backend/db/database.py
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# ============================================
# Database Configuration (SQLite locally, Postgres/Supabase via DATABASE_URL)
# ============================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
db_path = os.path.join(BASE_DIR, "data", "blind_evaluator.db")

env_db_url = os.getenv("DATABASE_URL", "").strip()

if env_db_url:
    # Normalize URL to use psycopg2 driver explicitly (SQLAlchemy 2.x may default to psycopg v3)
    if env_db_url.startswith("postgres://"):
        env_db_url = env_db_url.replace("postgres://", "postgresql+psycopg2://", 1)
    elif env_db_url.startswith("postgresql://"):
        env_db_url = env_db_url.replace("postgresql://", "postgresql+psycopg2://", 1)
    DATABASE_URL = env_db_url
    is_sqlite = False
    print("Database backend: PostgreSQL (via DATABASE_URL)")
else:
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    DATABASE_URL = f"sqlite:///{db_path}"
    is_sqlite = True
    print(f"Database backend: SQLite ({db_path}, exists={os.path.exists(db_path)})")

engine_kwargs = {"pool_pre_ping": True}
if is_sqlite:
    engine_kwargs["connect_args"] = {"check_same_thread": False, "timeout": 30}

engine = create_engine(DATABASE_URL, **engine_kwargs)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

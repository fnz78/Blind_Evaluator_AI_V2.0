# PHASE 5 – DATABASE INTEGRATION & STATE PERSISTENCE

## Project

Blind Evaluator System

## Overview

Phase 5 introduces persistent state management and database integration. It is divided into two parts:

- **Phase 5A**: Database Integration, Evaluation Storage and Session Tracking
- **Phase 5B**: Resume Evaluation System (Loading State on Restart)

---

# Phase 5A: Database Integration

## Objectives

- Extract student details (Name, Register Number, Subject) and store them in the `students` table.
- Record marks accurately (Give, Add, Reduce) in the `evaluations` table.
- Track current evaluation progress (Current Question, Total Marks) in the `sessions` table.
- Automatically recalculate total marks upon update.
- Ensure Voice confirmations accurately state previous and updated marks.

## Database Structure (SQLite)

- **Students Table**: `id`, `student_name`, `register_number`, `subject`
- **Evaluations Table**: `id`, `register_number`, `question_no`, `section`, `marks`
- **Sessions Table**: `id`, `register_number`, `current_question`, `total_marks`

## Key Code Components Implemented

### `backend/db/database.py` (Database Engine Setup)

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base

DATABASE_URL = "sqlite:///./blind_evaluator.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
```

### `backend/db/models.py` (SQLAlchemy Models)

```python
from sqlalchemy import Column, Integer, String
from backend.db.database import Base

class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True, index=True)
    student_name = Column(String)
    register_number = Column(String, unique=True)
    subject = Column(String)

class Evaluation(Base):
    __tablename__ = "evaluations"
    id = Column(Integer, primary_key=True, index=True)
    register_number = Column(String)
    question_no = Column(String)
    section = Column(String)
    marks = Column(Integer)

class SessionState(Base):
    __tablename__ = "sessions"
    id = Column(Integer, primary_key=True, index=True)
    register_number = Column(String)
    current_question = Column(Integer)
    total_marks = Column(Integer)
```

### `backend/db/crud.py` (Database Operations)

Handles operations such as `save_student`, `save_evaluation`, and `save_session` allowing create and update operations based on whether records already exist for the current register number.

---

# Phase 5B: Resume Evaluation System (Next Steps)

## Goals

- Load the most recent session from the database on startup.
- Populate `session["question_marks"]` with marks stored in the `evaluations` table.
- Automatically restore `session["total_marks"]` and `session["current_question"]`.
- Allow the evaluator to seamlessly pick up right where they left off if the system crashes or is restarted.

## Status

- **Phase 5A**: COMPLETED
- **Phase 5B**: PENDING

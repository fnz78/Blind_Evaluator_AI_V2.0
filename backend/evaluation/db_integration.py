"""
db_integration.py — Evaluation-to-Database Helper Wrappers
------------------------------------------------------------------------------
Purpose: Provides simple functions that open a SQLite session, call the
         matching CRUD helper in `backend/db/crud.py`, and always close the
         connection safely in a `finally` block.

Used by:
  - `backend/api/routes.py`       (save_student_to_db, save_session_to_db)
  - `backend/voice/action_engine.py` (save_student_to_db, save_marks_to_db, save_session_to_db)
"""

from backend.db.database import (
    SessionLocal
)

from backend.db.crud import (
    save_student,
    save_evaluation,
    save_session
)


def save_student_to_db(
    student_name,
    register_number,
    subject
):
    """Save a student record to SQLite (skips insert if register_number exists)."""

    db = SessionLocal()

    try:

        save_student(
            db,
            student_name,
            register_number,
            subject
        )

    finally:

        db.close()


def save_marks_to_db(
    register_number,
    question_no,
    section,
    marks
):
    """Insert or update marks for a single question in the `evaluations` table."""

    db = SessionLocal()

    try:

        save_evaluation(
            db,
            register_number,
            question_no,
            section,
            marks
        )

    finally:

        db.close()


def save_session_to_db(
    register_number,
    current_question,
    total_marks
):
    """Save the teacher's current question index and total marks in `sessions`."""

    db = SessionLocal()

    try:

        save_session(
            db,
            register_number,
            current_question,
            total_marks
        )

    finally:

        db.close()
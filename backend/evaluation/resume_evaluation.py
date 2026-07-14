# backend/evaluation/resume_evaluation.py
from backend.db.database import SessionLocal
from backend.db.crud import (
    get_evaluations,
    get_session
)

# ==========================
# LOAD PREVIOUS EVALUATION
# ==========================

def load_previous_evaluation(
    register_number
):
    db = SessionLocal()
    try:
        evaluations = get_evaluations(
            db,
            register_number
        )

        session_data = get_session(
            db,
            register_number
        )

        marks = {}
        total_marks = 0

        for item in evaluations:
            marks[item.question_no] = item.marks
            total_marks += item.marks

        return {
            "question_marks": marks,
            "total_marks": total_marks,
            "current_question": (
                session_data.current_question
                if session_data
                else 1
            )
        }
    finally:
        db.close()
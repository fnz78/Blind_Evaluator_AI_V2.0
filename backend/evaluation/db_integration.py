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
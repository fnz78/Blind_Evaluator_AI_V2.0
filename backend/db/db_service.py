from backend.db.database import SessionLocal

from backend.db.crud import (
    save_student,
    save_evaluation,
    save_session
)
from backend.db.models import (

    SessionState,
    Evaluation

)
# =====================================
# STORE STUDENT
# =====================================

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


# =====================================
# STORE EVALUATION
# =====================================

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


# =====================================
# STORE SESSION
# =====================================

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

# =====================================
# LOAD SESSION
# =====================================

def load_session_from_db(
    register_number
):

    db = SessionLocal()

    try:

        session_data = (

            db.query(SessionState)

            .filter(
                SessionState.register_number
                == register_number
            )

            .first()

        )

        return session_data

    finally:

        db.close()

# =====================================
# LOAD EVALUATIONS
# =====================================

def load_evaluations_from_db(
    register_number
):

    db = SessionLocal()

    try:

        evaluations = (

            db.query(Evaluation)

            .filter(
                Evaluation.register_number
                == register_number
            )

            .all()

        )

        return evaluations

    finally:

        db.close()
# ============================================
# SAVE FINAL RESULT TO DATABASE
# ============================================

def save_final_result_to_db(register_number, result):
    """Save final evaluation results to database"""
    from backend.db.models import FinalResult
    from backend.db.database import SessionLocal
    
    db = SessionLocal()
    
    try:
        # Check if record already exists
        existing = db.query(FinalResult).filter(
            FinalResult.register_number == register_number
        ).first()
        
        if existing:
            # Update existing record
            existing.total_marks = result["total_marks"]
            existing.percentage = result["percentage"]
            existing.grade = result["grade"]
            existing.section_a = result["section_a_total"]
            existing.section_b = result["section_b_total"]
            existing.section_c = result["section_c_total"]
        else:
            # Create new record
            final = FinalResult(
                register_number=register_number,
                total_marks=result["total_marks"],
                percentage=result["percentage"],
                grade=result["grade"],
                section_a=result["section_a_total"],
                section_b=result["section_b_total"],
                section_c=result["section_c_total"]
            )
            db.add(final)
        
        db.commit()
        print(f"Final result saved for {register_number}")
        
    except Exception as e:
        print(f" Error saving final result: {e}")
        db.rollback()
    finally:
        db.close()

# ============================================
# SAVE REVALUATION AUDIT
# ============================================

def save_revaluation_audit_to_db(register_number, question_no, old_marks, new_marks, reason, similarity):
    """Save revaluation audit to database"""
    from backend.db.database import SessionLocal
    from backend.db.models import RevaluationAudit
    import datetime
    
    db = SessionLocal()
    
    try:
        audit = RevaluationAudit(
            register_number=register_number,
            question_no=question_no,
            old_marks=old_marks,
            new_marks=new_marks,
            reason=reason,
            similarity=similarity,
            timestamp=datetime.datetime.now().isoformat()
        )
        db.add(audit)
        db.commit()
        db.refresh(audit)
        print(f" Revaluation audit saved: {question_no} {old_marks}->{new_marks}")
        return audit
    except Exception as e:
        print(f" Error saving audit: {e}")
        db.rollback()
        return None
    finally:
        db.close()


# ============================================
# GET REVALUATION HISTORY
# ============================================

def get_revaluation_history_from_db(register_number, question_no=None):
    """Get revaluation history from database"""
    from backend.db.database import SessionLocal
    from backend.db.models import RevaluationAudit
    
    db = SessionLocal()
    
    try:
        query = db.query(RevaluationAudit).filter(
            RevaluationAudit.register_number == register_number
        )
        
        if question_no:
            query = query.filter(RevaluationAudit.question_no == question_no)
        
        records = query.order_by(RevaluationAudit.timestamp.desc()).all()
        return records
    except Exception as e:
        print(f" Error fetching history: {e}")
        return []
    finally:
        db.close()
# ============================================
# GET STUDENT FROM DATABASE
# ============================================

def get_student_from_db(register_number):
    """
    Get student by register number
    Used by: GET /api/students/{register_number}
    """
    from backend.db.database import SessionLocal
    from backend.db.crud import get_student
    
    db = SessionLocal()
    try:
        return get_student(db, register_number)
    except Exception as e:
        print(f"Error getting student: {e}")
        return None
    finally:
        db.close()


# ============================================
# GET ALL STUDENTS FROM DATABASE
# ============================================

def get_all_students_from_db():
    """
    Get all students
    Used by: GET /api/students
    """
    from backend.db.database import SessionLocal
    from backend.db.crud import get_all_students
    
    db = SessionLocal()
    try:
        return get_all_students(db)
    except Exception as e:
        print(f"Error getting all students: {e}")
        return []
    finally:
        db.close()


# ============================================
# GET FINAL RESULT FROM DATABASE
# ============================================

def get_final_result_from_db(register_number):
    """
    Get final result for a student
    Used by: GET /api/result/{register_number}
    """
    from backend.db.database import SessionLocal
    from backend.db.crud import get_final_result
    
    db = SessionLocal()
    try:
        return get_final_result(db, register_number)
    except Exception as e:
        print(f"Error getting final result: {e}")
        return None
    finally:
        db.close()

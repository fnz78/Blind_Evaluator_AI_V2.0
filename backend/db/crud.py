from backend.db.models import (
    Student,
    Evaluation,
    SessionState
)


# =====================================
# SAVE STUDENT
# =====================================

def save_student(
    db,
    student_name,
    register_number,
    subject
):

    existing_student = (

        db.query(Student)

        .filter(
            Student.register_number
            == register_number
        )

        .first()

    )

    # -------------------------
    # STUDENT ALREADY EXISTS
    # -------------------------

    if existing_student:

        return existing_student

    # -------------------------
    # CREATE NEW STUDENT
    # -------------------------

    student = Student(

        student_name=student_name,

        register_number=register_number,

        subject=subject

    )

    db.add(student)

    db.commit()

    db.refresh(student)

    return student

# =====================================
# SAVE EVALUATION
# =====================================

def save_evaluation(
    db,
    register_number,
    question_no,
    section,
    marks
):

    existing = (

    db.query(Evaluation)

    .filter(
        Evaluation.register_number == register_number,
        Evaluation.question_no == question_no
    )

    .first()

    )

    if existing:

        existing.marks = marks

        existing.section = section

        db.commit()

        db.refresh(existing)

        return existing

    evaluation = Evaluation(

        register_number=register_number,

        question_no=question_no,

        section=section,

        marks=marks

    )

    db.add(evaluation)

    db.commit()

    db.refresh(evaluation)


    return evaluation

# =====================================
# SAVE SESSION
# =====================================

def save_session(
    db,
    register_number,
    current_question,
    total_marks
):

    existing = (

    db.query(SessionState)

    .filter(
        SessionState.register_number
        == register_number
    )

    .first()

    )

    if existing:

        existing.current_question = current_question

        existing.total_marks = total_marks

        db.commit()

        db.refresh(existing)

        return existing

    session = SessionState(

        register_number=register_number,

        current_question=current_question,

        total_marks=total_marks

    )

    db.add(session)

    db.commit()

    db.refresh(session)

    return session

# =====================================
# LOAD SESSION
# =====================================

def get_session(
    db,
    register_number
):

    return (

        db.query(SessionState)

        .filter(
            SessionState.register_number
            == register_number
        )

        .first()

    )

# =====================================
# LOAD EVALUATIONS
# =====================================

def get_evaluations(
    db,
    register_number
):

    return (

        db.query(Evaluation)

        .filter(
            Evaluation.register_number
            == register_number
        )

        .all()

    )
# =====================================
# SAVE REVALUATION AUDIT
# =====================================

def save_revaluation_audit(
    db,
    register_number,
    question_no,
    old_marks,
    new_marks,
    reason,
    similarity
):
    """Save revaluation audit record"""
    
    from backend.db.models import RevaluationAudit
    import datetime
    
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
    
    return audit


# =====================================
# GET REVALUATION HISTORY
# =====================================

def get_revaluation_history(
    db,
    register_number,
    question_no=None
):
    """Get revaluation history for a student"""
    
    from backend.db.models import RevaluationAudit
    
    query = db.query(RevaluationAudit).filter(
        RevaluationAudit.register_number == register_number
    )
    
    if question_no:
        query = query.filter(RevaluationAudit.question_no == question_no)
    
    return query.order_by(RevaluationAudit.timestamp.desc()).all()


# =====================================
# GET LATEST REVALUATION
# =====================================

def get_latest_revaluation(
    db,
    register_number,
    question_no
):
    """Get latest revaluation for a specific question"""
    
    from backend.db.models import RevaluationAudit
    
    return (
        db.query(RevaluationAudit)
        .filter(
            RevaluationAudit.register_number == register_number,
            RevaluationAudit.question_no == question_no
        )
        .order_by(RevaluationAudit.timestamp.desc())
        .first()
    )
# ============================================
# GET STUDENT BY REGISTER NUMBER
# ============================================

def get_student(db, register_number):
    """
    Get a single student by register number
    Used by: GET /api/students/{register_number}
    """
    return (
        db.query(Student)
        .filter(Student.register_number == register_number)
        .first()
    )


# ============================================
# GET ALL STUDENTS
# ============================================

def get_all_students(db):
    """
    Get all students from database
    Used by: GET /api/students
    """
    return (
        db.query(Student)
        .order_by(Student.student_name)
        .all()
    )


# ============================================
# GET FINAL RESULT
# ============================================

def get_final_result(db, register_number):
    """
    Get final result for a student
    Used by: GET /api/result/{register_number}
    """
    from backend.db.models import FinalResult
    
    return (
        db.query(FinalResult)
        .filter(FinalResult.register_number == register_number)
        .first()
    )
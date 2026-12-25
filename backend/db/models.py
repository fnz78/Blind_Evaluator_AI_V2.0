from sqlalchemy import (
    Column,
    Float,
    Integer,
    String
)

from backend.db.database import Base


# =====================================
# STUDENT TABLE
# =====================================

class Student(Base):

    __tablename__ = "students"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    student_name = Column(String)

    register_number = Column(
        String,
        unique=True
    )

    subject = Column(String)


# =====================================
# EVALUATION TABLE
# =====================================

class Evaluation(Base):

    __tablename__ = "evaluations"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    register_number = Column(
        String
    )

    question_no = Column(
        String
    )

    section = Column(
        String
    )

    marks = Column(
        Integer
    )


# =====================================
# SESSION TABLE
# =====================================

class SessionState(Base):

    __tablename__ = "sessions"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    register_number = Column(
        String
    )

    current_question = Column(
        Integer
    )

    total_marks = Column(
        Integer
    )
# =====================================
# FINAL RESULT TABLE
# =====================================

class FinalResult(Base):

    __tablename__ = "final_results"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    register_number = Column(
        String,
        unique=True
    )

    total_marks = Column(
        Integer
    )

    percentage = Column(
        Float
    )

    grade = Column(
        String
    )

    section_a = Column(
        Integer
    )

    section_b = Column(
        Integer
    )

    section_c = Column(
        Integer
    )

    evaluated_at = Column(
        String,
        default=lambda: str(__import__('datetime').datetime.now())
    )
# ============================================
# REVALUATION AUDIT TABLE
# ============================================

class RevaluationAudit(Base):
    __tablename__ = "revaluation_audit"
    
    id = Column(Integer, primary_key=True, index=True)
    register_number = Column(String)
    question_no = Column(String)
    old_marks = Column(Integer)
    new_marks = Column(Integer)
    reason = Column(String)
    similarity = Column(Integer)
    timestamp = Column(String)
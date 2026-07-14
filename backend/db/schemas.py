# Schemas will go here
from pydantic import BaseModel


# =====================================
# STUDENT SCHEMA
# =====================================

class StudentCreate(BaseModel):

    student_name: str

    register_number: str

    subject: str


# =====================================
# EVALUATION SCHEMA
# =====================================

class EvaluationCreate(BaseModel):

    register_number: str

    question_no: str

    section: str

    marks: int


# =====================================
# SESSION SCHEMA
# =====================================

class SessionCreate(BaseModel):

    register_number: str

    current_question: int

    total_marks: int
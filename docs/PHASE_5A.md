# PHASE 5A – DATABASE INTEGRATION & MARKS MANAGEMENT

## Project

Blind Evaluator System

## Phase

Phase 5A – Database Integration, Evaluation Storage and Session Tracking

---

# Purpose

Phase 5A connects the Blind Evaluator voice workflow with the SQLite database.

This phase ensures that:

* Student information is saved
* Evaluation marks are saved
* Evaluation session state is saved
* Marks updates are reflected in the database
* Total marks are calculated automatically
* Evaluation progress can be tracked

This phase creates the foundation for Phase 5B (Resume Evaluation).

---

# Objectives Completed

## Student Storage

The system automatically extracts:

* Student Name
* Register Number
* Subject

from the answer sheet.

The details are stored inside:

students table

Example:

Student Name:
Arun Kumar

Register Number:
MCA2026001

Subject:
DATA STRUCTURES

---

## Evaluation Storage

Whenever the evaluator confirms marks:

Example:

give 3 marks

yes

The system stores:

Register Number
Question Number
Section
Marks

inside the evaluations table.

Example:

MCA2026001
A1
A
3

---

## Session Storage

The system stores:

* Current Question
* Current Total Marks

inside the sessions table.

Example:

Register Number:
MCA2026001

Current Question:
8

Total Marks:
3

---

# Database Structure

## Students Table

Fields:

* id
* student_name
* register_number
* subject

Purpose:

Stores student information.

---

## Evaluations Table

Fields:

* id
* register_number
* question_no
* section
* marks

Purpose:

Stores marks awarded to each question.

---

## Sessions Table

Fields:

* id
* register_number
* current_question
* total_marks

Purpose:

Stores evaluation progress.

---

# Features Implemented

## Give Marks

Voice:

give 3 marks

yes

Result:

Question marks updated.

Database updated.

Session updated.

---

## Add Marks

Voice:

add 2 marks

yes

Result:

Existing marks increased.

Database updated.

Session updated.

---

## Reduce Marks

Voice:

reduce 1 mark

yes

Result:

Marks reduced.

Database updated.

Session updated.

---

## Show Marks

Voice:

show marks

Result:

Current question marks are announced.

---

## Show Total Marks

Voice:

total marks

Result:

Total marks are announced.

Example:

Total marks are 5 out of 60

---

# Navigation Compatibility

Phase 5A works with:

* next
* previous
* repeat
* go to question

Marks remain associated with the correct question.

---

# Improved Confirmation Logic

Before:

Question A1.
Marks recorded as 3.

After:

Question A1.

Previous marks were 0.

Updated marks are 3.

Total marks are 3 out of 60.

Purpose:

Provides better feedback to blind evaluators.

---

# Testing Completed

## Test 1

Student Save

Result:

PASS

Student stored successfully.

---

## Test 2

Evaluation Save

Result:

PASS

Marks stored successfully.

Example:

MCA2026001 A1 A 3

---

## Test 3

Session Save

Result:

PASS

Session information stored.

Example:

MCA2026001 8 3

---

## Test 4

Navigation

Result:

PASS

Question navigation working correctly.

---

## Test 5

Total Marks

Result:

PASS

Marks calculated correctly during the same evaluation session.

---

## Test 6

Overwrite Marks

Example:

A1 = 3

give 2 marks

yes

Result:

A1 updated to 2.

PASS

---

## Test 7

Add Marks

Example:

A1 = 1

add 2 marks

yes

Result:

A1 becomes 3.

PASS

---

# Known Limitation

Current Phase 5A stores evaluation data but does not reload previous marks after application restart.

Example:

Session 1:

A1 = 3

Restart System

Session 2:

System does not automatically reload A1 = 3.

Reason:

Resume Evaluation is Phase 5B.

This behavior is expected.

---

# Phase 5A Deliverables

Completed:

✓ SQLite Database Connected

✓ Student Table

✓ Evaluation Table

✓ Session Table

✓ CRUD Operations

✓ Student Save

✓ Evaluation Save

✓ Session Save

✓ Marks Update

✓ Add Marks

✓ Reduce Marks

✓ Total Marks Calculation

✓ Navigation Compatibility

✓ Voice Confirmation Messages

✓ Database Testing

---

# Code Files Added in Phase 5A

## `backend/db/database.py`

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base

DATABASE_URL = "sqlite:///./blind_evaluator.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()
```

## `backend/db/models.py`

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

## `backend/db/crud.py`

```python
from backend.db.models import Student, Evaluation, SessionState

def save_student(db, student_name, register_number, subject):
    existing_student = db.query(Student).filter(Student.register_number == register_number).first()
    if existing_student:
        return existing_student
    student = Student(student_name=student_name, register_number=register_number, subject=subject)
    db.add(student)
    db.commit()
    db.refresh(student)
    return student

def save_evaluation(db, register_number, question_no, section, marks):
    existing = db.query(Evaluation).filter(Evaluation.register_number == register_number, Evaluation.question_no == question_no).first()
    if existing:
        existing.marks = marks
        existing.section = section
        db.commit()
        db.refresh(existing)
        return existing
    evaluation = Evaluation(register_number=register_number, question_no=question_no, section=section, marks=marks)
    db.add(evaluation)
    db.commit()
    db.refresh(evaluation)
    return evaluation
  
def save_session(db, register_number, current_question, total_marks):
    existing = db.query(SessionState).filter(SessionState.register_number == register_number).first()
    if existing:
        existing.current_question = current_question
        existing.total_marks = total_marks
        db.commit()
        db.refresh(existing)
        return existing
    session = SessionState(register_number=register_number, current_question=current_question, total_marks=total_marks)
    db.add(session)
    db.commit()
    db.refresh(session)
    return session
```

---

# Next Phase

Phase 5B

Resume Evaluation System

Goals:

* Load previous session
* Load previous marks
* Restore total marks
* Restore current question
* Continue evaluation after restart

Phase 5A Status:

COMPLETED

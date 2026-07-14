# backend/routes/rest_routes.py
import os
from typing import Dict, List, Optional, Any
from fastapi import APIRouter, HTTPException, Path, Query
from pydantic import BaseModel, Field

# Database & System engines
from sqlalchemy import text
from backend.db.database import SessionLocal
from backend.db.db_service import get_revaluation_history_from_db
from backend.voice.session_state import session
from backend.file_engine.file_indexer import build_file_index
from backend.file_engine.document_reader import read_document
from backend.parser.student_parser import extract_student_details
from backend.parser.question_parser import parse_questions
from backend.evaluation.validation_engine import validate_marks_change
from backend.evaluation.result_engine import calculate_best_marks
from backend.evaluation.answer_key_engine import check_question
from backend.evaluation.revaluation_engine import confirm_revaluation, start_revaluation
from backend.services.voice_service import process_command
from backend.db.db_service import save_student_to_db, save_session_to_db

router = APIRouter(prefix="/api")

# ============================================
# PYDANTIC DTO MODELS
# ============================================

class HealthResponse(BaseModel):
    status: str
    database: str
    voice_engine: str
    session_active: bool

class FileItem(BaseModel):
    id: int
    name: str
    path: str
    extension: str

class PaperSelection(BaseModel):
    file_id: int

class QuestionItem(BaseModel):
    index: int
    question_no: str
    section: str
    question: str
    answer: str

class SessionResponse(BaseModel):
    register_number: str
    student_name: str
    subject: str
    current_file: Optional[str]
    current_question: int
    current_marks: int
    total_marks: int
    best_n_total: int
    evaluation_started: bool
    evaluation_finished: bool
    questions: List[QuestionItem] = []
    question_marks: Dict[str, int] = {}
    attended: List[str] = []
    unattended: List[str] = []
    audit_history: List[AuditRecord] = []
    last_answer_check: Optional[Dict[str, Any]] = None


class QuestionDetailsResponse(BaseModel):
    question_no: str
    section: str
    question_text: str
    student_answer: str
    expected_answer: str
    similarity: float
    marks_assigned: int
    max_marks: int
    suggestion: str

class MarksMutation(BaseModel):
    question_no: str
    marks: int
    action_type: str = Field(..., description="Must be one of: give, add, reduce")

class RevaluationPayload(BaseModel):
    question_no: str
    new_marks: int
    reason: str

class ResultResponse(BaseModel):
    register_number: str
    total_marks: int
    percentage: float
    grade: str
    grade_description: str
    section_a_total: int
    section_b_total: int
    section_c_total: int

class AuditRecord(BaseModel):
    id: int
    register_number: str
    question_no: str
    old_marks: int
    new_marks: int
    reason: str
    similarity: int
    timestamp: str

class TextCommandPayload(BaseModel):
    command: str

class CommandResultResponse(BaseModel):
    command: str
    response: str
    session_state: SessionResponse

# ============================================
# API ENDPOINTS
# ============================================

@router.get("/health", response_model=HealthResponse)
def get_health():
    """Verify system services and database connectivity"""
    db_status = "online"
    try:
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
    except Exception as e:
        db_status = f"offline: {str(e)}"
    
    return HealthResponse(
        status="healthy",
        database=db_status,
        voice_engine="loaded",
        session_active=session.get("evaluation_started", False)
    )

@router.get("/files", response_model=List[FileItem])
def list_files():
    """Scan and list discovered student answer sheets"""
    try:
        indexed = build_file_index()
        # Store in session for opening later
        session["available_files"] = {fid: item["path"] for fid, item in indexed.items()}
        
        file_items = []
        for fid, item in indexed.items():
            fpath = item["path"]
            name = os.path.basename(fpath)
            ext = os.path.splitext(fpath)[1]
            file_items.append(FileItem(id=fid, name=name, path=fpath, extension=ext))
        return file_items
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to scan files: {str(e)}")

@router.post("/open-paper", response_model=SessionResponse)
def open_paper(payload: PaperSelection):
    """Open student answer sheet and parse metadata details"""
    available = session.get("available_files", {})
    if not available:
        indexed = build_file_index()
        available = {fid: item["path"] for fid, item in indexed.items()}
        session["available_files"] = available

    file_path = available.get(payload.file_id)
    if not file_path or not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File ID not found or path missing.")

    try:
        # Load file text
        text = read_document(file_path)
        
        # Reset session parameters
        session["current_file"] = file_path
        session["document_text"] = text
        session["question_marks"] = {}
        session["total_marks"] = 0
        session["best_n_total"] = 0
        session["maximum_marks"] = 60
        session["current_question"] = 1
        session["evaluation_started"] = True
        session["evaluation_finished"] = False
        
        # Extract student details
        student_details = extract_student_details(text)
        session["student_name"] = student_details.get("student_name", "Unknown Student")
        session["register_number"] = student_details.get("register_number", f"REG-{payload.file_id}")
        session["subject"] = student_details.get("subject", "DATA STRUCTURES")
        
        # Parse questions
        parsed = parse_questions(text)
        session["parsed_questions"] = parsed

        # Auto-load answer key
        from backend.evaluation.answer_key_engine import load_answer_key_by_subject
        answer_key = load_answer_key_by_subject(session["subject"])
        if answer_key:
            session["answer_key"] = answer_key

        # Save to DB
        save_student_to_db(
            student_name=session["student_name"],
            register_number=session["register_number"],
            subject=session["subject"]
        )
        
        save_session_to_db(
            register_number=session["register_number"],
            current_question=session["current_question"],
            total_marks=session["total_marks"]
        )

        return get_current_session_info()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading student paper: {str(e)}")

@router.get("/session", response_model=SessionResponse)
def get_session_details():
    """Retrieve current session context details"""
    return get_current_session_info()

@router.get("/question/{id}", response_model=QuestionDetailsResponse)
def get_question_details(question_no: str = Path(..., description="Question ID e.g. A1, B2")):
    """Get metadata, transcript, matching score, and suggestions for a question"""
    if not session.get("evaluation_started"):
        raise HTTPException(status_code=400, detail="No evaluation session started.")
        
    # Locate parsed answer
    student_ans = ""
    for q in session.get("parsed_questions", []):
        if q.get("question_no") == question_no:
            student_ans = q.get("answer", "")
            break
            
    # Run evaluation check
    check_res = check_question(question_no)
    
    # Expected key answer
    expected_ans = session.get("answer_key", {}).get(question_no, "Answer key reference not loaded.")
    marks = session.get("question_marks", {}).get(question_no, 0)
    
    # Extract section rules
    from backend.config import get_section_config
    sec_cfg = get_section_config(question_no[0] if question_no else "A", session.get("subject", ""))
    max_marks = sec_cfg.get("per_question", 3)

    return QuestionDetailsResponse(
        question_no=question_no,
        section=question_no[0] if question_no else "A",
        question_text=f"Question block {question_no}",
        student_answer=student_ans,
        expected_answer=expected_ans,
        similarity=float(check_res.get("similarity", 0.0)),
        marks_assigned=marks,
        max_marks=max_marks,
        suggestion=check_res.get("suggestion", "No recommendation.")
    )

@router.post("/marks", response_model=SessionResponse)
def mutate_marks(payload: MarksMutation):
    """Mutate question evaluation score (assign, add, reduce)"""
    if not session.get("evaluation_started"):
        raise HTTPException(status_code=400, detail="No active grading session.")
        
    q_no = payload.question_no
    marks = payload.marks
    action = payload.action_type.lower()
    
    current = session["question_marks"].get(q_no, 0)
    
    if action == "give":
        target = marks
    elif action == "add":
        target = current + marks
    elif action == "reduce":
        target = max(0, current - marks)
    else:
        raise HTTPException(status_code=400, detail="Invalid action_type. Must be: give, add, reduce")

    # Validate against constraints
    is_valid, err, _ = validate_marks_change(q_no, target, current)
    if not is_valid:
        raise HTTPException(status_code=400, detail=err)

    # Apply changes
    session["question_marks"][q_no] = target
    session["current_marks"] = target
    session["total_marks"] = sum(session["question_marks"].values())
    
    # Re-calculate Best-of-N
    best_res = calculate_best_marks(session["question_marks"])
    session["best_n_total"] = best_res["total_marks"]

    # Save to db
    save_session_to_db(
        register_number=session["register_number"],
        current_question=session["current_question"],
        total_marks=session["total_marks"]
    )
    
    from backend.db.db_service import save_marks_to_db
    save_marks_to_db(
        register_number=session["register_number"],
        question_no=q_no,
        section=q_no[0] if q_no else "A",
        marks=target
    )
    
    return get_current_session_info()

@router.post("/revaluate", response_model=SessionResponse)
def revaluate_marks(payload: RevaluationPayload):
    """Start and confirm score modifications (tracks audit history)"""
    if not session.get("register_number"):
        raise HTTPException(status_code=400, detail="Active student profile registration missing.")
        
    # Start revaluation context
    start_res = start_revaluation(payload.question_no)
    if start_res.get("error"):
        raise HTTPException(status_code=400, detail=start_res.get("message"))
        
    # Confirm revaluation context
    confirm_res = confirm_revaluation(
        question_no=payload.question_no,
        new_marks=payload.new_marks,
        reason=payload.reason
    )
    
    if confirm_res.get("error"):
        raise HTTPException(status_code=400, detail=confirm_res.get("message"))
        
    return get_current_session_info()

@router.get("/results", response_model=ResultResponse)
def evaluate_final_results():
    """Finalize evaluation scorecard, compute grade rules and write database logs"""
    if not session.get("evaluation_started"):
        raise HTTPException(status_code=400, detail="Active grading session not found.")
        
    try:
        from backend.evaluation.result_engine import finalize_evaluation
        from backend.db.db_service import save_final_result_to_db
        result = finalize_evaluation()
        
        save_final_result_to_db(
            register_number=session.get("register_number"),
            result=result
        )
        
        return ResultResponse(
            register_number=session.get("register_number", "UNKNOWN"),
            total_marks=result.get("total_marks", 0),
            percentage=float(result.get("percentage", 0.0)),
            grade=result.get("grade", "F"),
            grade_description=result.get("grade_description", "Fail"),
            section_a_total=result.get("section_a_total", 0),
            section_b_total=result.get("section_b_total", 0),
            section_c_total=result.get("section_c_total", 0)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history", response_model=List[AuditRecord])
def get_revaluation_history(register_number: str = Query(...)):
    """Fetch auditor historical alterations for a register index"""
    records = get_revaluation_history_from_db(register_number)
    
    audit_items = []
    for r in records:
        audit_items.append(AuditRecord(
            id=r.id,
            register_number=r.register_number,
            question_no=r.question_no,
            old_marks=r.old_marks,
            new_marks=r.new_marks,
            reason=r.reason if r.reason else "",
            similarity=r.similarity if r.similarity else 0,
            timestamp=r.timestamp if r.timestamp else ""
        ))
    return audit_items

@router.post("/voice-command", response_model=CommandResultResponse)
def run_voice_command():
    """Trigger microphone capturing loop on host server and process command output"""
    try:
        response_text = process_command(None)
        return CommandResultResponse(
            command="[VOICE STREAM]",
            response=response_text,
            session_state=get_current_session_info()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Voice capture error: {str(e)}")

@router.post("/text-command", response_model=CommandResultResponse)
def run_text_command(payload: TextCommandPayload):
    """Execute simulation CLI text parameters"""
    try:
        response_text = process_command(payload.command)
        return CommandResultResponse(
            command=payload.command,
            response=response_text,
            session_state=get_current_session_info()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Command execution error: {str(e)}")

# ============================================
# HELPER FUNCTIONS
# ============================================

def get_current_session_info() -> SessionResponse:
    """Pack global thread-safe variables into a session DTO"""
    raw_qs = session.get("parsed_questions", [])
    questions_list = []
    for q in raw_qs:
        questions_list.append(QuestionItem(
            index=q.get("index", 1),
            question_no=q.get("question_no", ""),
            section=q.get("section", ""),
            question=q.get("question", ""),
            answer=q.get("answer", "")
        ))
        
    from backend.evaluation.answer_key_engine import get_attended_from_answers
    attended, unattended = get_attended_from_answers()

    reg_no = session.get("register_number", "")
    audit_list = []
    if reg_no:
        try:
            records = get_revaluation_history_from_db(reg_no)
            for r in records:
                audit_list.append(AuditRecord(
                    id=r.id,
                    register_number=r.register_number,
                    question_no=r.question_no,
                    old_marks=r.old_marks,
                    new_marks=r.new_marks,
                    reason=r.reason,
                    similarity=r.similarity,
                    timestamp=r.timestamp
                ))
        except Exception as ex:
            print("Error loading audit history in session DTO:", ex)

    return SessionResponse(
        register_number=session.get("register_number", ""),
        student_name=session.get("student_name", ""),
        subject=session.get("subject", ""),
        current_file=os.path.basename(session["current_file"]) if session.get("current_file") else None,
        current_question=session.get("current_question", 1),
        current_marks=session.get("current_marks", 0),
        total_marks=session.get("total_marks", 0),
        best_n_total=session.get("best_n_total", 0),
        evaluation_started=session.get("evaluation_started", False),
        evaluation_finished=session.get("evaluation_finished", False),
        questions=questions_list,
        question_marks=session.get("question_marks", {}),
        attended=attended,
        unattended=unattended,
        audit_history=audit_list,
        last_answer_check=session.get("last_answer_check", None)
    )


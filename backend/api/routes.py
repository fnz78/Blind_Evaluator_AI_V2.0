"""
API Routes - All REST Endpoints
Blind Evaluator AI Backend API
"""

from fastapi import APIRouter, HTTPException
from typing import List, Optional
import os
from datetime import datetime
from pathlib import Path
import re

# Import models
from backend.api.models import (
    StudentResponse,
    StudentListResponse,
    MarkRequest,
    MarkResponse,
    EvaluationStatusResponse,
    EvaluationSummaryResponse,
    ResultResponse,
    RevaluationRequest,
    RevaluationResponse,
    RevaluationHistoryResponse,
    FileResponse,
    FileListResponse,
    FileOpenRequest,
    FileOpenResponse,
    AttendedQuestionsResponse,
    CheckAnswerRequest,
    CheckAnswerResponse,
    AnswerKeyResponse
)

# Import database services
from backend.db.db_service import (
    save_marks_to_db,
    save_session_to_db,
    load_session_from_db,
    load_evaluations_from_db,
    save_final_result_to_db,
    save_revaluation_audit_to_db,
    get_revaluation_history_from_db,
    get_student_from_db,
    get_all_students_from_db,
    get_final_result_from_db
)

# Import file engines
from backend.file_engine.file_discovery import scan_files, get_latest_file
from backend.file_engine.document_reader import read_document
from backend.parser.question_parser import parse_questions
from backend.parser.student_parser import extract_student_details

# Import evaluation engines
from backend.evaluation.result_engine import calculate_best_marks, finalize_evaluation
from backend.evaluation.answer_key_engine import (
    load_answer_key_by_subject,
    check_question,
    get_attended_from_answers
)

# Import session state
from backend.voice.session_state import session

# Import voice processing
from backend.voice.speech_to_text import transcribe_file
from backend.voice.intent_engine import detect_intent
from backend.voice.action_engine import execute_action
from backend.voice.text_to_speech import speak
from backend.voice.command_normalizer import normalize_command
from fastapi import UploadFile, File
import shutil
import tempfile

# ============================================
# CREATE ROUTER
# ============================================

router = APIRouter()

# ============================================
# HELPER: Extract student from filename
# ============================================

def extract_student_from_filename(filename: str):
    """
    Extract student details from filename
    """
    name = Path(filename).stem
    register = ""
    subject = "DS"  # Default
    
    # Try to extract register number
    register_match = re.search(r'MCA\d{7}', name, re.IGNORECASE)
    if register_match:
        register = register_match.group(0)
        name = name.replace(register, "").strip()
        name = name.replace("_", " ").replace("-", " ").strip()
    
    return {
        "student_name": name if name else "Unknown Student",
        "register_number": register if register else f"STU{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "subject": subject
    }

# ============================================
# HEALTH ENDPOINTS
# ============================================

@router.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Blind Evaluator AI"
    }

# ============================================
# STUDENT ENDPOINTS
# ============================================

@router.get("/students", response_model=StudentListResponse, tags=["Students"])
async def get_all_students():
    """Get list of all students"""
    try:
        students = get_all_students_from_db()
        
        return StudentListResponse(
            students=[
                StudentResponse(
                    id=s.id,
                    student_name=s.student_name,
                    register_number=s.register_number,
                    subject=s.subject
                )
                for s in students
            ],
            total=len(students)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/students/{register_number}", response_model=StudentResponse, tags=["Students"])
async def get_student(register_number: str):
    """Get student by register number"""
    try:
        student = get_student_from_db(register_number)
        
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        return StudentResponse(
            id=student.id,
            student_name=student.student_name,
            register_number=student.register_number,
            subject=student.subject
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================
# FILE ENDPOINTS
# ============================================

@router.get("/files", response_model=FileListResponse, tags=["Files"])
async def list_files():
    """List all available answer sheets"""
    try:
        from backend.file_engine.file_indexer import build_file_index
        session["available_files"] = build_file_index()
        files = scan_files()
        file_list = []
        
        for file_path in files:
            p = Path(file_path)
            file_list.append(
                FileResponse(
                    filename=p.name,
                    path=str(p),
                    size=p.stat().st_size,
                    modified_time=datetime.fromtimestamp(p.stat().st_mtime).isoformat(),
                    extension=p.suffix
                )
            )
        
        latest = get_latest_file()
        latest_name = Path(latest).name if latest else None
        
        return FileListResponse(
            files=file_list,
            total=len(file_list),
            latest_file=latest_name
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/files/open", response_model=FileOpenResponse, tags=["Files"])
async def open_file(request: FileOpenRequest):
    """Open and parse an answer sheet file"""
    from backend.config import ANSWER_SHEET_DIR
    
    try:
        file_path = Path(ANSWER_SHEET_DIR) / request.filename
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail=f"File not found: {request.filename}")
        
        # Read document
        text = read_document(str(file_path))
        if not text:
            raise HTTPException(status_code=400, detail="Could not read file or file is empty")
        
        # Extract student details
        details = extract_student_details(text)
        
        # Parse questions
        questions = parse_questions(text)
        if not questions:
            raise HTTPException(status_code=400, detail="No questions found in file")
        
        # Store in session
        session["current_file"] = request.filename
        session["document_text"] = text
        session["parsed_questions"] = questions
        session["student_name"] = details.get("student_name", "Unknown Student")
        session["register_number"] = details.get("register_number", f"STU{datetime.now().strftime('%Y%m%d%H%M%S')}")
        session["subject"] = details.get("subject", "DS")
        
        # Save student to database
        from backend.evaluation.db_integration import save_student_to_db, save_session_to_db
        from backend.db.db_service import load_evaluations_from_db, load_session_from_db
        
        save_student_to_db(
            session["student_name"],
            session["register_number"],
            session["subject"]
        )
        
        # Load previous session & marks
        saved_marks = load_evaluations_from_db(session["register_number"])
        session["question_marks"] = {}
        for item in saved_marks:
            session["question_marks"][item.question_no] = item.marks
            
        saved_session = load_session_from_db(session["register_number"])
        if saved_session:
            session["current_question"] = saved_session.current_question
            session["total_marks"] = saved_session.total_marks
        else:
            session["current_question"] = 1
            session["total_marks"] = 0
            save_session_to_db(session["register_number"], 1, 0)
            
        # Set current marks based on active question
        current_idx = session["current_question"] - 1
        if 0 <= current_idx < len(questions):
            active_q = questions[current_idx]
            session["current_marks"] = session["question_marks"].get(active_q.get("question_no"), 0)
        else:
            session["current_marks"] = 0
            
        # Try to load answer key
        if session.get("subject"):
            answer_key = load_answer_key_by_subject(session["subject"])
            if answer_key:
                session["answer_key"] = answer_key
        
        return FileOpenResponse(
            filename=request.filename,
            register_number=session["register_number"],
            student_name=session["student_name"],
            subject=session["subject"],
            questions_found=len(questions),
            total_questions=len(questions),
            preview=questions[0].get("question", "")[:100] + "..." if questions else ""
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================
# EVALUATION ENDPOINTS
# ============================================

@router.get("/evaluation/{register_number}", response_model=EvaluationSummaryResponse, tags=["Evaluation"])
async def get_evaluation(register_number: str):
    """Get complete evaluation for a student"""
    try:
        evaluations = load_evaluations_from_db(register_number)
        
        question_marks = {}
        for eval_obj in evaluations:
            question_marks[eval_obj.question_no] = eval_obj.marks
        
        questions = session.get("parsed_questions", [])
        
        question_list = []
        total_marks = 0
        max_marks = 0
        section_breakdown = {"A": 0, "B": 0, "C": 0}
        
        for q in questions:
            q_no = q.get("question_no")
            marks = question_marks.get(q_no, 0)
            max_m = 3 if q_no and q_no.startswith("A") else (5 if q_no and q_no.startswith("B") else 10)
            
            question_list.append({
                "index": q.get("index"),
                "question_no": q_no,
                "section": q.get("section"),
                "question": q.get("question"),
                "answer": q.get("answer", ""),
                "marks": marks,
                "max_marks": max_m
            })
            
            total_marks += marks
            max_marks += max_m
            
            if q_no and q_no.startswith("A"):
                section_breakdown["A"] += marks
            elif q_no and q_no.startswith("B"):
                section_breakdown["B"] += marks
            elif q_no and q_no.startswith("C"):
                section_breakdown["C"] += marks
        
        return EvaluationSummaryResponse(
            register_number=register_number,
            student_name=session.get("student_name", ""),
            subject=session.get("subject", ""),
            questions=question_list,
            total_marks=total_marks,
            max_marks=max_marks,
            section_breakdown=section_breakdown,
            is_finished=session.get("evaluation_finished", False)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/evaluation/status/{register_number}", response_model=EvaluationStatusResponse, tags=["Evaluation"])
async def get_evaluation_status(register_number: str):
    """Get current evaluation status"""
    try:
        session_data = load_session_from_db(register_number)
        evaluations = load_evaluations_from_db(register_number)
        questions = session.get("parsed_questions", [])
        
        current_q = session_data.current_question if session_data else 1
        total_marks = session_data.total_marks if session_data else 0
        answered = len(evaluations)
        total_q = len(questions)
        
        current_q_no = ""
        if questions and current_q <= len(questions):
            current_q_no = questions[current_q - 1].get("question_no", "")
        
        return EvaluationStatusResponse(
            register_number=register_number,
            student_name=session.get("student_name", ""),
            subject=session.get("subject", ""),
            current_question=current_q,
            current_question_no=current_q_no,
            total_marks=total_marks,
            total_questions=total_q,
            answered_questions=answered,
            percentage_complete=(answered / total_q * 100) if total_q > 0 else 0,
            is_finished=session.get("evaluation_finished", False),
            section_breakdown=None
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/evaluation/marks", response_model=MarkResponse, tags=["Evaluation"])
async def save_marks(request: MarkRequest):
    """Save or update marks for a question"""
    try:
        max_marks = 3 if request.question_no.startswith("A") else (5 if request.question_no.startswith("B") else 10)
        if request.marks > max_marks:
            raise HTTPException(status_code=400, detail=f"Marks cannot exceed {max_marks} for this question")
        
        save_marks_to_db(
            request.register_number,
            request.question_no,
            request.section,
            request.marks
        )
        
        if "question_marks" not in session:
            session["question_marks"] = {}
        session["question_marks"][request.question_no] = request.marks
        session["current_marks"] = request.marks
        
        total = sum(session["question_marks"].values())
        session["total_marks"] = total
        
        current_q = session.get("current_question", 1)
        save_session_to_db(request.register_number, current_q, total)
        
        return MarkResponse(
            register_number=request.register_number,
            question_no=request.question_no,
            section=request.section,
            marks=request.marks
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================
# RESULT ENDPOINTS
# ============================================

@router.get("/result/{register_number}", response_model=ResultResponse, tags=["Results"])
async def get_result(register_number: str):
    """Get final result for a student"""
    try:
        result = get_final_result_from_db(register_number)
        
        if not result:
            raise HTTPException(status_code=404, detail="Result not found")
        
        grade_map = {
            "O": "Outstanding",
            "A": "Excellent",
            "B": "Very Good",
            "C": "Good",
            "D": "Pass",
            "F": "Fail"
        }
        grade_desc = grade_map.get(result.grade, "Pass" if result.grade else "")

        return ResultResponse(
            register_number=result.register_number,
            student_name=session.get("student_name", ""),
            subject=session.get("subject", ""),
            total_marks=result.total_marks,
            max_marks=60,
            percentage=result.percentage,
            grade=result.grade,
            grade_description=grade_desc,
            section_a_total=result.section_a,
            section_a_max=15,
            section_b_total=result.section_b,
            section_b_max=25,
            section_c_total=result.section_c,
            section_c_max=20,
            section_a_best_used=[],
            section_b_best_used=[],
            section_c_best_used=[],
            evaluated_at=result.evaluated_at
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/result/calculate/{register_number}", response_model=ResultResponse, tags=["Results"])
async def calculate_result(register_number: str):
    """Calculate and save final result"""
    try:
        evaluations = load_evaluations_from_db(register_number)
        question_marks = {}
        for eval_obj in evaluations:
            question_marks[eval_obj.question_no] = eval_obj.marks
        
        if not question_marks:
            raise HTTPException(status_code=400, detail="No marks found for this student")
        
        result = calculate_best_marks(question_marks)
        save_final_result_to_db(register_number, result)
        
        session["final_result"] = result
        session["evaluation_finished"] = True
        
        return ResultResponse(
            register_number=register_number,
            student_name=session.get("student_name", ""),
            subject=session.get("subject", ""),
            total_marks=result["total_marks"],
            max_marks=result["max_marks"],
            percentage=result["percentage"],
            grade=result["grade"],
            grade_description=result["grade_description"],
            section_a_total=result["section_a_total"],
            section_a_max=result["section_a_max"],
            section_b_total=result["section_b_total"],
            section_b_max=result["section_b_max"],
            section_c_total=result["section_c_total"],
            section_c_max=result["section_c_max"],
            section_a_best_used=result.get("section_a_best_used", []),
            section_b_best_used=result.get("section_b_best_used", []),
            section_c_best_used=result.get("section_c_best_used", []),
            evaluated_at=datetime.now().isoformat()
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================
# ANSWER KEY ENDPOINTS
# ============================================

@router.get("/answerkey/{subject}", response_model=AnswerKeyResponse, tags=["Answer Key"])
async def get_answer_key(subject: str):
    """Get answer key for a subject"""
    try:
        answer_key = load_answer_key_by_subject(subject)
        if not answer_key:
            raise HTTPException(status_code=404, detail=f"Answer key not found for subject: {subject}")
        
        return AnswerKeyResponse(
            subject=subject,
            answer_key=answer_key,
            total_questions=len(answer_key)
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/answerkey/check", response_model=CheckAnswerResponse, tags=["Answer Key"])
async def check_answer(request: CheckAnswerRequest):
    """Check student answer against answer key"""
    try:
        if not request.student_answer:
            questions = session.get("parsed_questions", [])
            for q in questions:
                if q.get("question_no") == request.question_no:
                    request.student_answer = q.get("answer", "")
                    break
        
        if not request.student_answer:
            raise HTTPException(status_code=400, detail=f"No answer found for question {request.question_no}")
        
        result = check_question(request.question_no)
        
        if result.get("error"):
            raise HTTPException(status_code=400, detail=result.get("message"))
        
        return CheckAnswerResponse(
            question_no=request.question_no,
            student_answer=request.student_answer,
            expected_answer=result.get("expected_answer", ""),
            similarity=result.get("similarity", 0),
            fuzzy_score=result.get("fuzzy_score", 0),
            keyword_score=result.get("keyword_score", 0),
            matched_keywords=result.get("matched_keywords", []),
            missing_keywords=result.get("missing_keywords", []),
            suggestion=result.get("suggestion", ""),
            suggested_marks=result.get("suggested_marks", 0),
            max_marks=result.get("max_marks", 10),
            section=result.get("section", ""),
            skipped=result.get("skipped", False),
            is_longer=result.get("is_longer", False),
            student_word_count=result.get("student_word_count", 0),
            expected_word_count=result.get("expected_word_count", 0)
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================
# REVALUATION ENDPOINTS
# ============================================

@router.post("/revaluation/update", response_model=RevaluationResponse, tags=["Revaluation"])
async def revaluate_question(request: RevaluationRequest):
    """Update marks with audit trail"""
    try:
        evaluations = load_evaluations_from_db(request.register_number)
        old_marks = 0
        for eval_obj in evaluations:
            if eval_obj.question_no == request.question_no:
                old_marks = eval_obj.marks
                break
        
        if request.new_marks == old_marks:
            raise HTTPException(status_code=400, detail="New marks same as old marks")
        
        save_marks_to_db(
            request.register_number,
            request.question_no,
            "A" if request.question_no.startswith("A") else ("B" if request.question_no.startswith("B") else "C"),
            request.new_marks
        )
        
        audit = save_revaluation_audit_to_db(
            request.register_number,
            request.question_no,
            old_marks,
            request.new_marks,
            request.reason or "Revaluation requested",
            85
        )
        
        return RevaluationResponse(
            register_number=request.register_number,
            question_no=request.question_no,
            old_marks=old_marks,
            new_marks=request.new_marks,
            reason=request.reason,
            similarity=85,
            timestamp=datetime.now().isoformat()
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/revaluation/history/{register_number}", response_model=RevaluationHistoryResponse, tags=["Revaluation"])
async def get_revaluation_history(register_number: str):
    """Get revaluation history for a student"""
    try:
        history = get_revaluation_history_from_db(register_number)
        
        history_list = []
        for record in history:
            history_list.append(
                RevaluationResponse(
                    register_number=record.register_number,
                    question_no=record.question_no,
                    old_marks=record.old_marks,
                    new_marks=record.new_marks,
                    reason=record.reason,
                    similarity=record.similarity,
                    timestamp=record.timestamp
                )
            )
        
        return RevaluationHistoryResponse(
            register_number=register_number,
            history=history_list,
            total_changes=len(history_list)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================
# ATTENDED QUESTIONS ENDPOINTS
# ============================================

@router.get("/attended/{register_number}", response_model=AttendedQuestionsResponse, tags=["Evaluation"])
async def get_attended_questions(register_number: str):
    """Get list of attended and unattended questions"""
    try:
        attended, unattended = get_attended_from_answers()
        total = len(attended) + len(unattended)
        
        return AttendedQuestionsResponse(
            register_number=register_number,
            attended=attended,
            unattended=unattended,
            attended_count=len(attended),
            total_count=total,
            percentage=(len(attended) / total * 100) if total > 0 else 0
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================
# FILES ENDPOINT
# ============================================

@router.get("/files", response_model=List[dict], tags=["Files"])
async def get_available_files():
    """Get the list of available answer sheet files"""
    try:
        from backend.file_engine.file_discovery import scan_files
        from backend.file_engine.file_indexer import build_file_index
        import os
        
        session["available_files"] = build_file_index()
        scanned = scan_files()
        result = []
        for idx, file_path in enumerate(scanned):
            filename = os.path.basename(file_path)
            result.append({
                "id": idx + 1,
                "name": filename,
                "path": file_path
            })
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================
# SESSION ENDPOINT
# ============================================

@router.get("/session", tags=["Session"])
async def get_current_session():
    """Get the current state of the backend session"""
    from backend.evaluation.answer_key_engine import get_attended_from_answers
    attended, unattended = get_attended_from_answers()
    
    from backend.db.db_service import get_revaluation_history_from_db
    reg_no = session.get("register_number", "")
    audit_list = []
    if reg_no:
        try:
            records = get_revaluation_history_from_db(reg_no)
            for r in records:
                audit_list.append({
                    "id": r.id,
                    "register_number": r.register_number,
                    "question_no": r.question_no,
                    "old_marks": r.old_marks,
                    "new_marks": r.new_marks,
                    "reason": r.reason,
                    "similarity": r.similarity,
                    "timestamp": r.timestamp
                })
        except Exception as ex:
            print("Error loading audit history in session DTO:", ex)

    # Dynamically resolve current_marks from active question to avoid sync issues
    current_q = session.get("current_question", 1)
    questions = session.get("parsed_questions", [])
    current_marks = 0
    if questions and 1 <= current_q <= len(questions):
        active_q_no = questions[current_q - 1].get("question_no")
        current_marks = session.get("question_marks", {}).get(active_q_no, 0)
    session["current_marks"] = current_marks

    return {
        "register_number": session.get("register_number", ""),
        "student_name": session.get("student_name", ""),
        "subject": session.get("subject", ""),
        "current_file": session.get("current_file", None),
        "current_question": session.get("current_question", 1),
        "current_marks": current_marks,
        "total_marks": session.get("total_marks", 0),
        "best_n_total": session.get("best_n_total", 0),
        "evaluation_started": session.get("evaluation_started", False),
        "evaluation_finished": session.get("evaluation_finished", False),
        "questions": questions,
        "question_marks": session.get("question_marks", {}),
        "attended": attended,
        "unattended": unattended,
        "audit_history": audit_list,
        "last_answer_check": session.get("last_answer_check", None)
    }



# ============================================
# VOICE COMMAND ENDPOINT
# ============================================

@router.post("/voice/command", tags=["Voice"])
async def process_voice_command(audio: UploadFile = File(...)):
    """Process a voice command uploaded as an audio file"""
    temp_file_path = ""
    try:
        # Save uploaded file to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as temp_file:
            shutil.copyfileobj(audio.file, temp_file)
            temp_file_path = temp_file.name

        # Transcribe audio
        transcript = transcribe_file(temp_file_path)
        
        if not transcript:
            return {"transcript": "", "intent": "unknown", "response": "Could not understand audio."}

        # Normalize command
        normalized = normalize_command(transcript)
        
        # Detect intent
        intent, value = detect_intent(normalized)
        
        # Execute backend action
        response_text = execute_action(intent, value)
        
        # Text-to-Speech confirmation on the backend (handled by frontend speak endpoint)
        # speak(response_text)
        
        return {
            "transcript": transcript,
            "normalized": normalized,
            "intent": intent,
            "value": value,
            "response": response_text
        }
    except Exception as e:
        print(f"Voice Command Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Cleanup temp file
        if temp_file_path and os.path.exists(temp_file_path):
            os.remove(temp_file_path)


from pydantic import BaseModel

class TextCommandRequest(BaseModel):
    command: str

@router.post("/text-command", tags=["Voice"])
async def process_text_command(request: TextCommandRequest):
    """Process a text command directly"""
    try:
        normalized = normalize_command(request.command)
        intent, value = detect_intent(normalized)
        response_text = execute_action(intent, value)
        # speak(response_text)
        return {
            "transcript": request.command,
            "normalized": normalized,
            "intent": intent,
            "value": value,
            "response": response_text
        }
    except Exception as e:
        print(f"Text Command Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/voice/start", tags=["Voice"])
async def start_voice_listening():
    """Start voice listening session"""
    session["is_listening"] = True
    return {"status": "success", "message": "Voice listening started"}


@router.post("/voice/stop", tags=["Voice"])
async def stop_voice_listening():
    """Stop voice listening session"""
    session["is_listening"] = False
    return {"status": "success", "message": "Voice listening stopped"}


from typing import Optional

class SpeakRequest(BaseModel):
    text: str
    rate: Optional[int] = None
    volume: Optional[float] = None


@router.post("/speak", tags=["Voice"])
async def speak_text(request: SpeakRequest):
    """Speak text on the backend using female voice"""
    from fastapi.concurrency import run_in_threadpool
    try:
        await run_in_threadpool(speak, request.text, request.rate, request.volume)
        return {"status": "success", "message": "Spoken successfully"}
    except Exception as e:
        print(f"Speak Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/speak/stop", tags=["Voice"])
async def stop_speak():
    """Stop/Interrupt any active speech on the backend"""
    try:
        from backend.voice.text_to_speech import stop_speaking
        stop_speaking()
        return {"status": "success", "message": "Speech stopped"}
    except Exception as e:
        print(f"Stop Speak Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))



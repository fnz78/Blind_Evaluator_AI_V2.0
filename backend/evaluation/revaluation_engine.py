"""
PHASE 10: REVALUATION ENGINE - COMPLETE VERSION
Handles marks changes with audit trail, validations, and undo
"""

from backend.voice.session_state import session
from backend.db.database import SessionLocal
from backend.db.models import RevaluationAudit
from backend.evaluation.validation_engine import validate_marks_change, validate_revaluation_evidence
from backend.evaluation.answer_key_engine import check_question
import datetime

# ============================================
# START REVALUATION
# ============================================
def start_revaluation(question_no):
    """
    Start revaluation for a question
    FIRST asks: "Do you want to change marks?" then shows evidence
    """
    
    # ============================================
    # VALIDATION 1: Check if file is loaded
    # ============================================
    
    if not session.get("parsed_questions"):
        return {
            "error": True,
            "message": "No questions loaded. Please open a file first."
        }
    
    # ============================================
    # VALIDATION 2: Check if answer key is loaded
    # ============================================
    
    if not session.get("answer_key"):
        return {
            "error": True,
            "message": "No answer key loaded. Please load answer key first."
        }
    
    # ============================================
    # VALIDATION 3: Check if question exists
    # ============================================
    
    questions = session.get("parsed_questions", [])
    question_exists = any(q.get("question_no") == question_no for q in questions)
    if not question_exists:
        return {
            "error": True,
            "message": f"Question {question_no} does not exist."
        }
    
    # ============================================
    # VALIDATION 4: Check if question was attempted
    # ============================================
    
    question_marks = session.get("question_marks", {})
    current_marks = question_marks.get(question_no, 0)
    
    # Check if student actually wrote an answer
    answer = ""
    for q in questions:
        if q.get("question_no") == question_no:
            answer = q.get("answer", "")
            break
    
    if not answer or not answer.strip():
        return {
            "error": True,
            "message": f"Question {question_no} was skipped by the student. No marks to revaluate."
        }
    
    # ============================================
    # FIX: Ask for confirmation FIRST
    # ============================================
    
    # Store pending revaluation with "confirm" step
    session["pending_revaluation"] = {
        "question_no": question_no,
        "old_marks": current_marks,
        "step": "confirm"  # ← Step 1: Ask if teacher wants to change
    }
    session["pending_question"] = question_no
    
    return {
        "success": True,
        "question_no": question_no,
        "current_marks": current_marks,
        "message": (
            f"Question {question_no}. "
            f"Current marks: {current_marks}. "
            f"Do you want to change the marks? "
            f"Say yes or no."
        )
    }

# ============================================
# CONFIRM REVALUATION INTENT
# ============================================

def confirm_revaluation_intent():
    """
    Called when teacher says "yes" to revaluation confirmation
    Shows evidence and asks for new marks
    """
    
    pending = session.get("pending_revaluation", {})
    question_no = pending.get("question_no")
    
    if not question_no:
        return {
            "error": True,
            "message": "No pending revaluation found. Say revaluate first."
        }
    
    current_marks = pending.get("old_marks", 0)
    
    # ============================================
    # Get evidence from check answer
    # ============================================
    
    evidence = session.get("last_answer_check", {})
    
    # If no recent evidence, get fresh evidence
    if evidence.get("question_no") != question_no:
        from backend.evaluation.answer_key_engine import check_question
        evidence = check_question(question_no)
        
        if evidence.get("error"):
            return {
                "error": True,
                "message": "Please check answer first using 'check answer'."
            }
    
    # ============================================
    # FIX: Get section and max marks
    # ============================================
    
    # Get section from evidence or parse from question_no
    section = evidence.get("section", "")
    max_marks = evidence.get("max_marks", 0)
    
    if not section or not max_marks:
        from backend.config import get_subject_config
        config = get_subject_config(session.get("subject", ""))
        
        if question_no and question_no.startswith("A"):
            section = "A"
            max_marks = config.get("per_question_a", 3)
        elif question_no and question_no.startswith("B"):
            section = "B"
            max_marks = config.get("per_question_b", 5)
        elif question_no and question_no.startswith("C"):
            section = "C"
            max_marks = config.get("per_question_c", 10)
        else:
            section = "Unknown"
            max_marks = 10
    
    # Update pending with section info
    session["pending_revaluation"]["step"] = "change"
    session["pending_revaluation"]["evidence"] = evidence
    session["pending_revaluation"]["section"] = section
    session["pending_revaluation"]["max_marks"] = max_marks
    
    # ============================================
    # Build dynamic message with section info
    # ============================================
    return {
        "success": True,
        "question_no": question_no,
        "current_marks": current_marks,
        "evidence": evidence,
        "section": section,
        "max_marks": max_marks,
        "message": (
            f"Revaluating {question_no}. "
            f"Student answer: {evidence.get('student_answer', '')}. "
            f"Expected answer: {evidence.get('expected_answer', '')}. "
            f"Similarity: {evidence.get('similarity', 0)}%. "
            f"Section {section}: max {max_marks} marks. "
            f"{evidence.get('suggestion', '')}. "
            f"Say 'give X marks' (max {max_marks}), 'add X marks', 'reduce X marks', or say 'no' to cancel."
        )
    }

# ============================================
# CONFIRM REVALUATION
# ============================================
def confirm_revaluation(question_no, new_marks, reason=None):
    """
    Confirm revaluation with validations
    """
    
    # ============================================
    # VALIDATION 1: Check pending revaluation
    # ============================================
    
    pending = session.get("pending_revaluation", {})
    if not pending or pending.get("question_no") != question_no:
        return {
            "error": True,
            "message": "No pending revaluation found. Say revaluate first."
        }
    
    old_marks = pending.get("old_marks", 0)
    old_total = pending.get("old_total", session.get("total_marks", 0))
    evidence = pending.get("evidence", {})
    section = pending.get("section", "")
    max_marks = pending.get("max_marks", 0)
    # ============================================
    # VALIDATION 2: Validate marks change
    # ============================================
    
    is_valid, error_message, details = validate_marks_change(question_no, new_marks, old_marks)
    
    if not is_valid:
        return {
            "error": True,
            "message": error_message
        }
    # ============================================
    # FIX: Only proceed if marks actually changed
    # ============================================
    
    if old_marks == new_marks:
        # Marks didn't change - just clear pending and return
        session["pending_revaluation"] = None
        session["pending_question"] = None
        session["pending_action"] = None
        session["pending_value"] = 0
        return {
            "success": True,
            "old_marks": old_marks,
            "new_marks": new_marks,
            "message": f"Question {question_no} marks unchanged ({new_marks} marks). No changes recorded."
        }

    # ============================================
    # VALIDATION 3: Validate marks change
    # ============================================
    
    is_valid, error_message, details = validate_marks_change(question_no, new_marks, old_marks)
    
    if not is_valid:
        return {
            "error": True,
            "message": error_message
        }
    # ============================================
    # UPDATE MARKS
    # ============================================
    
    # Update session marks
    session["question_marks"][question_no] = new_marks
    session["current_marks"] = new_marks
    
    # Recalculate total
    session["total_marks"] = sum(session["question_marks"].values())
    
    # Recalculate Best of N total
    from backend.evaluation.result_engine import calculate_best_marks
    best_n_result = calculate_best_marks(session["question_marks"])
    session["best_n_total"] = best_n_result["total_marks"]
    
    # ============================================
    # GENERATE REASON
    # ============================================
    
    if not reason:
        similarity = evidence.get("similarity", 0)
        if similarity >= 80:
            reason = f"Student answer matches expected ({similarity}% similarity)"
        elif similarity >= 60:
            reason = f"Partial match with expected ({similarity}% similarity)"
        else:
            reason = "Teacher re-evaluated the answer"
    
    # ============================================
    # SAVE AUDIT TRAIL
    # ============================================
    
    save_revaluation_audit(
        session.get("register_number"),
        question_no,
        old_marks,
        new_marks,
        reason,
        evidence.get("similarity", 0)
    )
    
    # ============================================
    # SAVE TO DATABASE
    # ============================================
    
    from backend.db.db_service import save_marks_to_db, save_session_to_db
    
    save_marks_to_db(
        session.get("register_number"),
        question_no,
        question_no[0] if question_no else "A",
        new_marks
    )
    
    save_session_to_db(
        session.get("register_number"),
        session.get("current_question", 1),
        session.get("total_marks", 0)
    )
    
    # ============================================
    # CLEAR PENDING
    # ============================================
    # Get old total before clearing
    old_total = pending.get("old_total", session.get("total_marks", 0))
    session["pending_revaluation"] = None
    session["pending_question"] = None
    
    # ============================================
    # CALCULATE PERCENTAGE AND GRADE
    # ============================================
    
    percentage = (session["total_marks"] / session["maximum_marks"]) * 100
    
    if percentage >= 90:
        grade = "O"
        grade_desc = "Outstanding"
    elif percentage >= 80:
        grade = "A"
        grade_desc = "Excellent"
    elif percentage >= 70:
        grade = "B"
        grade_desc = "Very Good"
    elif percentage >= 60:
        grade = "C"
        grade_desc = "Good"
    elif percentage >= 50:
        grade = "D"
        grade_desc = "Pass"
    else:
        grade = "F"
        grade_desc = "Fail"
    
    return {
        "success": True,
        "question_no": question_no,
        "old_marks": old_marks,
        "new_marks": new_marks,
        "old_total": old_total,
        "new_total": session["total_marks"],
        "reason": reason,
        "grade": grade,
        "grade_description": grade_desc,
        "percentage": round(percentage, 2),
        "total_marks": session["total_marks"],
        "message": (
            f"Question {question_no} revaluated from {old_marks} to {new_marks}. "
            f"Total marks changed from {old_total} to {session['total_marks']} out of {session['maximum_marks']}. "
            f"Percentage: {round(percentage, 2)}%. "
            f"Grade: {grade}. {grade_desc}. "
            f"Reason: {reason}."
        )
    }

# ============================================
# CANCEL REVALUATION
# ============================================

def cancel_revaluation():
    """Cancel pending revaluation"""
    
    # Check if there's actually something to cancel
    if session.get("pending_revaluation") is None:
        return {
            "success": True,
            "message": "No pending revaluation to cancel."
        }
    
    session["pending_revaluation"] = None
    session["pending_question"] = None
    
    return {
        "success": True,
        "message": "Revaluation cancelled."
    }



# ============================================
# AUDIT TRAIL FUNCTIONS
# ============================================
def save_revaluation_audit(register_number, question_no, old_marks, new_marks, reason, similarity):
    """Save revaluation record to database"""
    
    if not register_number:
        print(" No register number, skipping audit save")
        return None
    
    try:
        from backend.db.db_service import save_revaluation_audit_to_db
        
        result = save_revaluation_audit_to_db(
            register_number,
            question_no,
            old_marks,
            new_marks,
            reason,
            similarity
        )
        
        if result:
            print(f"\n Revaluation audit saved!")
            print(f"   - Question: {question_no}")
            print(f"   - Old marks: {old_marks}")
            print(f"   - New marks: {new_marks}")
            print(f"   - Similarity: {similarity}%")
            print(f"   - Reason: {reason}")
            print(f"   - ID: {result.id}\n")
        else:
            print(f"Failed to save revaluation audit")
            
        return result
        
    except ImportError as e:
        print(f"Could not import db_service function: {e}")
        return None
    except Exception as e:
        print(f"Error saving audit: {e}")
        return None

# ============================================
# GET REVALUATION HISTORY
# ============================================
def get_revaluation_history(register_number, question_no=None):
    """Get revaluation history for a student"""
    
    if not register_number:
        return []
    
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


def format_history_for_voice(records):
    """Format history records for TTS output"""
    
    if not records:
        return "No revaluation history found."
    
    # ============================================
    # FIX: Group by question and show latest only
    # ============================================
    
    # Group by question and get latest record
    latest_by_question = {}
    for r in records:
        q_no = r.question_no
        if q_no not in latest_by_question:
            latest_by_question[q_no] = r
        else:
            # Keep the latest (by timestamp)
            if r.timestamp > latest_by_question[q_no].timestamp:
                latest_by_question[q_no] = r
    
    # Convert to list
    unique_records = list(latest_by_question.values())
    
    if len(unique_records) == 1:
        r = unique_records[0]
        return (
            f"1 revaluation found. "
            f"{r.question_no}: {r.old_marks} → {r.new_marks} marks. "
            f"Reason: {r.reason}. "
            f"Similarity: {r.similarity}%. "
            f"Date: {r.timestamp[:10]}."
        )
    
    response = f"{len(unique_records)} revaluations found. "
    for i, r in enumerate(unique_records[:3]):
        response += (
            f"{r.question_no}: {r.old_marks} → {r.new_marks}. "
            f"Reason: {r.reason[:30]}... "
        )
        if i < len(unique_records) - 1 and i < 2:
            response += "Next: "
    
    if len(unique_records) > 3:
        response += f"And {len(unique_records) - 3} more."
    
    return response

# ============================================
# UNDO FUNCTIONS
# ============================================

def undo_revaluation(question_no):
    """Undo the last revaluation for a question"""
    
    register_number = session.get("register_number")
    if not register_number:
        return {
            "error": True,
            "message": "No student loaded. Please open a file first."
        }
    
    # Get history
    records = get_revaluation_history(register_number, question_no)
    
    if not records:
        return {
            "error": True,
            "message": f"No revaluation history found for {question_no}."
        }
    
    # Get last record (first in list due to desc order)
    last_record = records[0]
    
    # Revert to old marks
    old_marks = session["question_marks"].get(question_no, 0)
    new_marks = last_record.old_marks
    
    # Validate revert
    is_valid, error_message, _ = validate_marks_change(question_no, new_marks, old_marks)
    
    if not is_valid:
        return {
            "error": True,
            "message": f"Cannot undo: {error_message}"
        }
    
    # Update session
    session["question_marks"][question_no] = new_marks
    session["current_marks"] = new_marks
    session["total_marks"] = sum(session["question_marks"].values())
    
    # Save to database
    from backend.db.db_service import save_marks_to_db
    save_marks_to_db(
        register_number,
        question_no,
        question_no[0] if question_no else "A",
        new_marks
    )
    
    return {
        "success": True,
        "question_no": question_no,
        "reverted_to": new_marks,
        "message": (
            f"Undo successful. {question_no} reverted from {old_marks} to {new_marks} marks."
        )
    }
"""
VALIDATION ENGINE - Shared validation for all marks operations
Prevents duplication across give_marks, add_marks, reduce_marks, revaluate
"""

from backend.voice.session_state import session
from backend.config import get_subject_config, get_section_config


def get_section_limits(question_no):
    """
    Get section limits for a question
    Returns: dict with max_per_question, best_n, section_max
    """
    section = question_no[0] if question_no else "A"
    
    section_limits = {
        "A": {"max_per_question": 3, "best_n": 5, "section_max": 15},
        "B": {"max_per_question": 5, "best_n": 5, "section_max": 25},
        "C": {"max_per_question": 10, "best_n": 2, "section_max": 20}
        }
    
    return section_limits.get(section, {"max_per_question": 10, "best_n": 999, "section_max": 999})


def calculate_section_total(section, question_marks):
    """Calculate section total with Best of N"""
    
    # Get all marks in this section
    section_marks = []
    for q_no, m in question_marks.items():
        if q_no.startswith(section):
            section_marks.append(m)
    
    # Sort descending
    section_marks.sort(reverse=True)
    
    # Apply Best of N
    limits = get_section_limits(f"{section}1")
    best_n_marks = section_marks[:limits["best_n"]]
    section_total = sum(best_n_marks)
    
    return section_total, limits["best_n"], limits["section_max"]


def validate_marks_change(question_no, new_marks, old_marks=0):
    """
    Comprehensive validation for any marks change
    
    Returns: (is_valid, error_message, details)
    """
    
    # ============================================
    # VALIDATION 1: Marks cannot be negative
    # ============================================
    
    if new_marks < 0:
        return False, "Marks cannot be negative.", None
    
    # ============================================
    # VALIDATION 2: Per-question max limit
    # ============================================
    
    limits = get_section_limits(question_no)
    if new_marks > limits["max_per_question"]:
        return False, (
            f"Question {question_no} cannot exceed {limits['max_per_question']} marks. "
            f"Section {question_no[0]} allows maximum {limits['max_per_question']} marks per question."
        ), None
    
    # ============================================
    # VALIDATION 3: Section ceiling with Best of N
    # ============================================
    
    # Get current question_marks
    question_marks = session.get("question_marks", {}).copy()
    
    # Update with new marks
    question_marks[question_no] = new_marks
    
    # Calculate section total
    section = question_no[0] if question_no else "A"
    section_total, best_n, section_max = calculate_section_total(section, question_marks)
    
    if section_total > section_max:
        return False, (
            f"Section {section} would exceed {section_max} marks. "
            f"Best {best_n} marks would be {section_total}. "
            f"Please choose a lower mark."
        ), None
    
    # ============================================
    # VALIDATION 4: Overall total limit (60 marks)
    # ============================================
    
    from backend.evaluation.result_engine import calculate_best_marks
    best_n_result = calculate_best_marks(question_marks)
    total = best_n_result["total_marks"]
    subject = session.get("subject", "")
    config = get_subject_config(subject)
    total_max = config.get("total_max", 60)
    if total > total_max:
        return False, (
            f"Total marks would exceed {total_max}. "
            f"Current total would be {total}. "
            f"Please choose a lower mark."
        ), None
    
    # ============================================
    # SUCCESS - All validations passed
    # ============================================
    
    return True, None, {
        "total": total,
        "section_total": section_total,
        "section": section,
        "best_n": best_n,
        "section_max": section_max,
        "limits": limits
    }


def validate_revaluation_evidence(question_no):
    """
    Validate that evidence exists for revaluation
    """
    
    # Check if answer key is loaded
    if not session.get("answer_key"):
        return False, "No answer key loaded. Please load answer key first."
    
    # Check if question has evidence
    evidence = session.get("last_answer_check", {})
    if evidence.get("question_no") != question_no:
        return False, f"No recent evidence found for {question_no}. Please check answer first."
    
    return True, None
"""
PHASE 8: Result Calculation Engine - DYNAMIC VERSION
Uses config for all values - No hardcoding
"""

from backend.voice.session_state import session
from backend.config import get_subject_config, DEFAULT_CONFIG


def calculate_best_marks(question_marks):
    """
    Calculate final marks using best-of-N selection
    Uses dynamic config for all values
    """
    
    # Get subject-specific configuration
    subject = session.get("subject", "")
    config = get_subject_config(subject)
    
    # Extract config values
    section_a_max = config.get("section_a_max", DEFAULT_CONFIG["section_a_max"])
    section_b_max = config.get("section_b_max", DEFAULT_CONFIG["section_b_max"])
    section_c_max = config.get("section_c_max", DEFAULT_CONFIG["section_c_max"])
    total_max = config.get("total_max", DEFAULT_CONFIG["total_max"])
    
    section_a_count = config.get("section_a_count", 7)
    section_b_count = config.get("section_b_count", 7)
    section_c_count = config.get("section_c_count", 3)
    
    best_a = config.get("best_a", 5)
    best_b = config.get("best_b", 5)
    best_c = config.get("best_c", 2)
    
    per_question_a = config.get("per_question_a", 3)
    per_question_b = config.get("per_question_b", 5)
    per_question_c = config.get("per_question_c", 10)
    
    # ============================================
    # SECTION A: Best N out of M
    # ============================================
    
    section_a_marks = []
    for i in range(1, section_a_count + 1):
        q_no = f"A{i}"
        if q_no in question_marks:
            marks = min(question_marks[q_no], per_question_a)
            section_a_marks.append(marks)
        else:
            section_a_marks.append(0)
    
    section_a_marks.sort(reverse=True)
    best_a_selected = section_a_marks[:best_a]
    section_a_total = sum(best_a_selected)
    
    # ============================================
    # SECTION B: Best N out of M
    # ============================================
    
    section_b_marks = []
    for i in range(1, section_b_count + 1):
        q_no = f"B{i}"
        if q_no in question_marks:
            marks = min(question_marks[q_no], per_question_b)
            section_b_marks.append(marks)
        else:
            section_b_marks.append(0)
    
    section_b_marks.sort(reverse=True)
    best_b_selected = section_b_marks[:best_b]
    section_b_total = sum(best_b_selected)
    
    # ============================================
    # SECTION C: Best N out of M
    # ============================================
    
    section_c_marks = []
    for i in range(1, section_c_count + 1):
        q_no = f"C{i}"
        if q_no in question_marks:
            marks = min(question_marks[q_no], per_question_c)
            section_c_marks.append(marks)
        else:
            section_c_marks.append(0)
    
    section_c_marks.sort(reverse=True)
    best_c_selected = section_c_marks[:best_c]
    section_c_total = sum(best_c_selected)
    
    # ============================================
    # TOTAL CALCULATION
    # ============================================
    
    total_marks = section_a_total + section_b_total + section_c_total
    
    percentage = (total_marks / total_max) * 100 if total_max > 0 else 0
    
    # ============================================
    # GRADE CALCULATION
    # ============================================
    
    if percentage >= 90:
        grade = "O"
        grade_description = "Outstanding"
    elif percentage >= 80:
        grade = "A"
        grade_description = "Excellent"
    elif percentage >= 70:
        grade = "B"
        grade_description = "Very Good"
    elif percentage >= 60:
        grade = "C"
        grade_description = "Good"
    elif percentage >= 50:
        grade = "D"
        grade_description = "Pass"
    else:
        grade = "F"
        grade_description = "Fail"
    
    # ============================================
    # RETURN RESULT
    # ============================================
    
    return {
        "section_a_total": section_a_total,
        "section_a_max": section_a_max,
        "section_a_best_used": best_a_selected,
        "section_b_total": section_b_total,
        "section_b_max": section_b_max,
        "section_b_best_used": best_b_selected,
        "section_c_total": section_c_total,
        "section_c_max": section_c_max,
        "section_c_best_used": best_c_selected,
        "total_marks": total_marks,
        "max_marks": total_max,
        "percentage": round(percentage, 2),
        "grade": grade,
        "grade_description": grade_description
    }


def finalize_evaluation():
    """
    Calculate and store final evaluation result
    Called when teacher says "finish evaluation"
    """
    
    question_marks = session.get("question_marks", {})
    
    if not question_marks:
        return {
            "error": True,
            "message": "No marks assigned yet. Please evaluate at least one question before finishing."
        }
    
    result = calculate_best_marks(question_marks)
    
    session["final_result"] = result
    session["evaluation_finished"] = True
    
    return result


def get_spoken_result():
    """
    Generate spoken result text for blind teacher
    """
    
    if not session.get("evaluation_finished"):
        result = finalize_evaluation()
        if result.get("error"):
            return result["message"]
    else:
        result = session["final_result"]
    
    spoken = (
        f"Evaluation completed. "
        f"Section A: {result['section_a_total']} out of {result['section_a_max']}. "
        f"Section B: {result['section_b_total']} out of {result['section_b_max']}. "
        f"Section C: {result['section_c_total']} out of {result['section_c_max']}. "
        f"Total: {result['total_marks']} out of {result['max_marks']}. "
        f"Percentage: {result['percentage']} percent. "
        f"Grade: {result['grade']}. {result['grade_description']}."
    )
    
    return spoken


def get_section_breakdown():
    """
    Get detailed section breakdown
    """
    
    if not session.get("evaluation_finished"):
        result = finalize_evaluation()
        if result.get("error"):
            return None
    else:
        result = session["final_result"]
    
    return {
        "section_a": {
            "obtained": result["section_a_total"],
            "maximum": result["section_a_max"],
            "best_questions": result["section_a_best_used"]
        },
        "section_b": {
            "obtained": result["section_b_total"],
            "maximum": result["section_b_max"],
            "best_questions": result["section_b_best_used"]
        },
        "section_c": {
            "obtained": result["section_c_total"],
            "maximum": result["section_c_max"],
            "best_questions": result["section_c_best_used"]
        }
    }
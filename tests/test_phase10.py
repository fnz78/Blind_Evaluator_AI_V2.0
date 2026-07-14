"""
PHASE 10: Revaluation Engine Tests
Run: python -m tests.test_phase10
"""

import sys
sys.path.insert(0, '.')

from backend.voice.session_state import session
from backend.evaluation.validation_engine import validate_marks_change, get_section_limits
from backend.evaluation.revaluation_engine import start_revaluation, confirm_revaluation, cancel_revaluation


def setup_test_session():
    """Setup mock session for testing"""
    session["question_marks"] = {
        "A1": 3, "A2": 3, "A3": 3, "A4": 3, "A5": 3,
        "B1": 5, "B3": 4, "B5": 5,
        "C1": 10, "C3": 8
    }
    session["parsed_questions"] = [
        {"question_no": "A1", "answer": "Stack works on LIFO"},
        {"question_no": "A3", "answer": ""},  # Skipped
    ]
    session["answer_key"] = {"A1": "Stack follows LIFO principle"}
    session["last_answer_check"] = {
        "question_no": "A1",
        "student_answer": "Stack works on LIFO",
        "expected_answer": "Stack follows LIFO principle",
        "similarity": 85,
        "suggestion": "Excellent"
    }
    session["maximum_marks"] = 60
    session["register_number"] = "MCA2026004"
    session["pending_revaluation"] = None
    session["pending_question"] = None


def test_section_limits():
    """Test 1: Section limits are correct"""
    
    limits = get_section_limits("A1")
    assert limits["max_per_question"] == 3
    assert limits["best_n"] == 5
    assert limits["section_max"] == 15
    
    limits = get_section_limits("B1")
    assert limits["max_per_question"] == 5
    assert limits["best_n"] == 5
    assert limits["section_max"] == 25
    
    limits = get_section_limits("C1")
    assert limits["max_per_question"] == 10
    assert limits["best_n"] == 2
    assert limits["section_max"] == 20
    
    print("✅ Test 1: Section Limits PASSED")


def test_validate_marks_change():
    """Test 2: Marks validation"""
    
    setup_test_session()
    
    # Valid change
    is_valid, error, details = validate_marks_change("A1", 3)
    assert is_valid == True
    assert error is None
    
    # Exceed per-question max
    is_valid, error, details = validate_marks_change("A1", 4)
    assert is_valid == False
    assert "cannot exceed" in error
    
    # Negative marks
    is_valid, error, details = validate_marks_change("A1", -1)
    assert is_valid == False
    assert "negative" in error
    
    print("✅ Test 2: Marks Validation PASSED")


def test_start_revaluation():
    """Test 3: Start revaluation"""
    
    setup_test_session()
    
    # Valid revaluation
    result = start_revaluation("A1")
    assert result.get("error") is None
    assert "Question A1" in result["message"]
    
    # Skipped question
    result = start_revaluation("A3")
    assert result.get("error") == True
    assert "skipped" in result["message"]
    
    print("✅ Test 3: Start Revaluation PASSED")


def test_confirm_revaluation():
    """Test 4: Confirm revaluation"""
    
    setup_test_session()
    
    # ============================================
    # TEST 4a: Valid confirmation - same marks
    # ============================================
    
    session["pending_revaluation"] = {
        "question_no": "A1",
        "old_marks": 3,
        "evidence": {"similarity": 85, "suggestion": "Excellent"}
    }
    session["pending_question"] = "A1"
    
    result = confirm_revaluation("A1", 3)
    assert result.get("success") == True
    assert result["old_marks"] == 3
    assert result["new_marks"] == 3
    print("  ✅ Valid confirmation works")
    
    # ============================================
    # TEST 4b: Exceed max - should fail
    # ============================================
    
    # Reset pending data
    session["pending_revaluation"] = {
        "question_no": "A1",
        "old_marks": 3,
        "evidence": {"similarity": 85, "suggestion": "Excellent"}
    }
    session["pending_question"] = "A1"
    
    result = confirm_revaluation("A1", 4)
    error_msg = result.get("message", "")
    print(f"  📝 Error message: '{error_msg}'")
    assert result.get("error") == True
    # Check for any error phrase
    assert any(word in error_msg for word in ["cannot exceed", "exceed", "max", "maximum"]), \
        f"Expected error about exceeding limit, got: {error_msg}"
    
    print("✅ Test 4: Confirm Revaluation PASSED")


def run_all():
    print("=" * 40)
    print("PHASE 10: Revaluation Tests")
    print("=" * 40)
    
    test_section_limits()
    test_validate_marks_change()
    test_start_revaluation()
    test_confirm_revaluation()
    
    print("=" * 40)
    print("✅ ALL TESTS PASSED! Phase 10 is ready.")
    print("=" * 40)


if __name__ == "__main__":
    run_all()
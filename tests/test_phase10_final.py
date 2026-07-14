"""
Phase 10 Final Test
Run: python -m tests.test_phase10_final
"""

import sys
sys.path.insert(0, '.')

from backend.voice.session_state import session
from backend.evaluation.answer_key_engine import compare_answer, check_question
from backend.evaluation.revaluation_engine import start_revaluation, confirm_revaluation, confirm_revaluation_intent


def test_compare_answer_with_keywords():
    """Test keyword matching"""
    
    # Setup
    session["question_marks"] = {"A1": 2}
    session["parsed_questions"] = [{"question_no": "A1", "answer": "Stack works on LIFO"}]
    session["answer_key"] = {"A1": "A stack follows LIFO. Push and pop are main operations."}
    
    result = check_question("A1")
    
    print(f"  Similarity: {result.get('similarity', 0)}%")
    print(f"  Suggestion: {result.get('suggestion', '')[:50]}...")
    print(f"  Section: {result.get('section', 'Unknown')}")
    print(f"  Max Marks: {result.get('max_marks', 0)}")
    
    assert result.get("similarity", 0) > 0, "Similarity should be > 0"
    assert result.get("section") == "A", "Section should be A"
    assert result.get("max_marks") == 3, "Max marks should be 3 for Section A"
    
    print("✅ Test: compare_answer_with_keywords PASSED")


def test_revaluate_with_section_info():
    """Test revaluation with section info"""
    
    # Setup
    session["question_marks"] = {"A1": 2}
    session["parsed_questions"] = [{"question_no": "A1", "answer": "Stack works on LIFO"}]
    session["answer_key"] = {"A1": "A stack follows LIFO"}
    session["maximum_marks"] = 60
    session["register_number"] = "MCA2026004"
    session["last_answer_check"] = check_question("A1")
    
    # Step 1: Start revaluation → confirmation
    result = start_revaluation("A1")
    print(f"  Step 1: {result.get('message', '')[:50]}...")
    
    # Step 2: Simulate teacher saying "yes" → evidence with section info
    result2 = confirm_revaluation_intent()
    print(f"  Step 2: {result2.get('message', '')[:100]}...")
    
    # Check Step 2 has section info
    assert "Section A" in result2.get("message", ""), "Should mention Section A"
    assert "max 3 marks" in result2.get("message", ""), "Should mention max 3 marks"
    
    print("✅ Test: revaluate_with_section_info PASSED")


def test_confirm_revaluation_with_grade():
    """Test revaluation confirmation with grade"""
    
    # Setup
    session["question_marks"] = {"A1": 2}
    session["pending_revaluation"] = {
        "question_no": "A1",
        "old_marks": 2,
        "evidence": {"similarity": 85, "suggestion": "Excellent"}
    }
    session["maximum_marks"] = 60
    session["register_number"] = "MCA2026004"
    
    result = confirm_revaluation("A1", 3)
    
    print(f"  Message: {result.get('message', '')}")
    
    assert result.get("success") == True, "Should be successful"
    assert "Percentage" in result.get("message", ""), "Should show percentage"
    assert "Grade" in result.get("message", ""), "Should show grade"
    
    print("✅ Test: confirm_revaluation_with_grade PASSED")


def run_all():
    print("=" * 40)
    print("PHASE 10: Final Tests")
    print("=" * 40)
    
    test_compare_answer_with_keywords()
    test_revaluate_with_section_info()
    test_confirm_revaluation_with_grade()
    
    print("=" * 40)
    print("✅ ALL TESTS PASSED! Phase 10 is working!")
    print("=" * 40)


if __name__ == "__main__":
    run_all()
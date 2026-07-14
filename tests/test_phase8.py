"""
Phase 8 Test Suite
Run with: python -m tests.test_phase8
"""

import sys
sys.path.insert(0, '.')

from backend.evaluation.result_engine import calculate_best_marks


def test_perfect_score():
    """Test 1: All questions full marks = 60/60"""
    
    marks = {}
    # Section A: All 3 marks
    for i in range(1, 8):
        marks[f"A{i}"] = 3
    # Section B: All 5 marks
    for i in range(1, 8):
        marks[f"B{i}"] = 5
    # Section C: All 10 marks
    for i in range(1, 4):
        marks[f"C{i}"] = 10
    
    result = calculate_best_marks(marks)
    
    assert result["section_a_total"] == 15, f"Section A: Expected 15, got {result['section_a_total']}"
    assert result["section_b_total"] == 25, f"Section B: Expected 25, got {result['section_b_total']}"
    assert result["section_c_total"] == 20, f"Section C: Expected 20, got {result['section_c_total']}"
    assert result["total_marks"] == 60, f"Total: Expected 60, got {result['total_marks']}"
    assert result["grade"] == "O", f"Grade: Expected O, got {result['grade']}"
    
    print(" Test 1: Perfect Score PASSED")


def test_average_score():
    """Test 2: Average scores across all sections"""
    
    marks = {}
    # Section A: All 2 marks
    for i in range(1, 8):
        marks[f"A{i}"] = 2
    # Section B: All 3 marks
    for i in range(1, 8):
        marks[f"B{i}"] = 3
    # Section C: All 6 marks
    for i in range(1, 4):
        marks[f"C{i}"] = 6
    
    result = calculate_best_marks(marks)
    
    # Best 5 of 7 with all 2s = 10
    assert result["section_a_total"] == 10
    # Best 5 of 7 with all 3s = 15
    assert result["section_b_total"] == 15
    # Best 2 of 3 with all 6s = 12
    assert result["section_c_total"] == 12
    
    print(" Test 2: Average Score PASSED")


def test_missing_questions():
    """Test 3: Some questions not attempted (0 marks)"""
    
    marks = {
        "A1": 3, "A2": 3, "A3": 3, "A4": 3, "A5": 3,  # Only 5 questions in A
        "B1": 5, "B2": 5, "B3": 5, "B4": 5, "B5": 5,  # Only 5 questions in B
        "C1": 10, "C2": 10  # Only 2 questions in C
    }
    
    result = calculate_best_marks(marks)
    
    assert result["section_a_total"] == 15, "Section A should take all 5 available"
    assert result["section_b_total"] == 25, "Section B should take all 5 available"
    assert result["section_c_total"] == 20, "Section C should take both available"
    
    print(" Test 3: Missing Questions PASSED")


def test_fail_grade():
    """Test 4: Failing grade (below 50%)"""
    
    marks = {
        "A1": 1, "A2": 1, "A3": 1,  # Only 3 marks in A
        "B1": 2, "B2": 2,  # Only 4 marks in B
        "C1": 3  # Only 3 marks in C
    }
    
    result = calculate_best_marks(marks)
    
    assert result["grade"] == "F", f"Expected F, got {result['grade']}"
    assert result["percentage"] < 50
    
    print(" Test 4: Fail Grade PASSED")


def test_section_b_b7():
    """Test 5: Verify B7 is included correctly"""
    
    marks = {
        "B1": 5, "B2": 5, "B3": 5, "B4": 5, "B5": 5, "B6": 0, "B7": 5
    }
    
    result = calculate_best_marks(marks)
    
    # Should take B1,B2,B3,B4,B5,B7 = 5 best of 7 (excludes B6=0)
    assert result["section_b_total"] == 25
    
    print(" Test 5: Section B with B7 PASSED")


def run_all_tests():
    print("=" * 50)
    print("PHASE 8: Result Calculation Engine Tests")
    print("=" * 50)
    
    test_perfect_score()
    test_average_score()
    test_missing_questions()
    test_fail_grade()
    test_section_b_b7()
    
    print("=" * 50)
    print(" ALL TESTS PASSED! Phase 8 is ready.")
    print("=" * 50)


if __name__ == "__main__":
    run_all_tests()
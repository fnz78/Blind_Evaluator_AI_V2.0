"""
PHASE 9: Quick Test Suite
Run: python -m tests.test_phase9
"""

import sys
sys.path.insert(0, '.')

from backend.evaluation.answer_key_engine import compare_answer


def test_correct_answer():
    result = compare_answer("Stack follows LIFO Last In First Out", "Stack follows LIFO Last In First Out")
    assert result["similarity"] >= 80, f"Expected >=80, got {result['similarity']}"
    print("✅ Correct Answer")


def test_wrong_answer():
    result = compare_answer("A queue is a data structure that follows FIFO", "Stack follows LIFO Last In First Out")
    assert result["similarity"] < 50, f"Expected <50, got {result['similarity']}"
    print("✅ Wrong Answer")


def test_skipped_answer():
    result = compare_answer("", "Stack follows LIFO")
    assert result["skipped"] == True
    print("✅ Skipped Answer")


def test_short_answer():
    # Short answers naturally have lower similarity
    result = compare_answer("Stack LIFO", "Stack follows LIFO Last In First Out principle")
    assert result["similarity"] >= 30, f"Expected >=30, got {result['similarity']}"
    print("✅ Short Answer")


def run_all():
    print("=" * 40)
    print("Phase 9 Tests")
    print("=" * 40)
    test_correct_answer()
    test_wrong_answer()
    test_skipped_answer()
    test_short_answer()
    print("=" * 40)
    print("✅ ALL PASSED")
    print("=" * 40)


if __name__ == "__main__":
    run_all()
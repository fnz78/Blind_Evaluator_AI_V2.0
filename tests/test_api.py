# tests/test_api.py
import sys
import os

# Adjust path to import backend
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.routes.rest_routes import (
    get_health,
    list_files,
    open_paper,
    get_session_details,
    get_question_details,
    mutate_marks,
    revaluate_marks,
    evaluate_final_results,
    get_revaluation_history,
    run_text_command,
    PaperSelection,
    MarksMutation,
    RevaluationPayload,
    TextCommandPayload
)

def test_health():
    data = get_health()
    assert data.status == "healthy"
    assert data.database in ["online", "offline"]

def test_files():
    data = list_files()
    assert isinstance(data, list)
    if len(data) > 0:
        item = data[0]
        assert item.id is not None
        assert item.name is not None
        assert item.path is not None

def test_entire_flow():
    # 1. Get files
    files = list_files()
    if not files:
        print("No files available for testing entire flow. Skipping flow tests.")
        return
        
    file_id = files[0].id
    
    # 2. Open paper
    payload = PaperSelection(file_id=file_id)
    session_data = open_paper(payload)
    assert session_data.evaluation_started is True
    reg_no = session_data.register_number
    assert reg_no is not None

    # 3. Get session
    session_details = get_session_details()
    assert session_details.register_number == reg_no

    # 4. Get question details for A1
    q_details = get_question_details(question_no="A1")
    assert q_details.question_no == "A1"
    assert q_details.student_answer is not None

    # 5. Mutate marks (give 2 marks)
    marks_payload = MarksMutation(
        question_no="A1",
        marks=2,
        action_type="give"
    )
    session_after_marks = mutate_marks(marks_payload)
    assert session_after_marks.total_marks == 2

    # 6. Revaluate marks (change to 3 marks)
    reval_payload = RevaluationPayload(
        question_no="A1",
        new_marks=3,
        reason="Corrected key match"
    )
    session_after_reval = revaluate_marks(reval_payload)
    assert session_after_reval.total_marks == 3

    # 7. Get history
    history = get_revaluation_history(register_number=reg_no)
    assert len(history) > 0
    assert history[0].question_no == "A1"
    assert history[0].new_marks == 3

    # 8. Get results
    results = evaluate_final_results()
    assert results.grade is not None
    assert results.total_marks is not None

    # 9. Text command execution
    cmd_payload = TextCommandPayload(command="question 2")
    cmd_res = run_text_command(cmd_payload)
    assert cmd_res.response is not None
    assert cmd_res.session_state.current_question == 2

if __name__ == "__main__":
    # Run tests using pytest
    import pytest
    sys.exit(pytest.main([__file__]))

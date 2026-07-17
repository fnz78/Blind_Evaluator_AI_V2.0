# tests/test_api.py
import sys
import os
from fastapi.testclient import TestClient

# Adjust path to import backend modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.app import app

client = TestClient(app)

def test_health():
    print("Running health check test...")
    # Test root endpoint
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert data["service"] == "Blind Evaluator AI"

    # Test detailed health endpoint
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    print("[OK] Health check test PASSED")

def test_files():
    print("Running files discovery test...")
    response = client.get("/api/files")
    assert response.status_code == 200
    data = response.json()
    
    # Check structure
    assert "files" in data
    assert "total" in data
    assert isinstance(data["files"], list)
    
    if data["total"] > 0:
        file_item = data["files"][0]
        assert "filename" in file_item
        assert "path" in file_item
        assert "extension" in file_item
    print("[OK] Files discovery test PASSED")

def test_entire_flow():
    print("Running end-to-end evaluation flow test...")
    # 1. List files to pick one
    response = client.get("/api/files")
    assert response.status_code == 200
    files_data = response.json()
    
    if files_data["total"] == 0:
        print("⚠️ No answer sheets available in data/answer_sheets. Skipping entire flow test.")
        return
        
    target_filename = files_data["files"][0]["filename"]
    print(f"  Target File: {target_filename}")

    # 2. Open paper
    response = client.post("/api/files/open", json={"filename": target_filename})
    assert response.status_code == 200
    open_data = response.json()
    assert open_data["filename"] == target_filename
    reg_no = open_data["register_number"]
    assert reg_no is not None
    print(f"  Register Number: {reg_no}")

    # 3. Retrieve session details
    response = client.get("/api/session")
    assert response.status_code == 200
    session_data = response.json()
    assert session_data["register_number"] == reg_no
    assert len(session_data["questions"]) > 0
    
    # Get first question
    first_q = session_data["questions"][0]["question_no"]
    print(f"  First Question: {first_q}")

    # 4. Save/update marks (give 2 marks)
    response = client.post("/api/evaluation/marks", json={
        "register_number": reg_no,
        "question_no": first_q,
        "section": first_q[0],
        "marks": 2
    })
    assert response.status_code == 200
    marks_data = response.json()
    assert marks_data["marks"] == 2
    assert marks_data["question_no"] == first_q

    # 5. Revaluate marks (change to 3 marks with reason)
    response = client.post("/api/revaluation/update", json={
        "register_number": reg_no,
        "question_no": first_q,
        "new_marks": 3,
        "reason": "Corrected key match"
    })
    assert response.status_code == 200
    reval_data = response.json()
    assert reval_data["old_marks"] == 2
    assert reval_data["new_marks"] == 3
    assert reval_data["reason"] == "Corrected key match"

    # 6. Fetch revaluation history
    response = client.get(f"/api/revaluation/history/{reg_no}")
    assert response.status_code == 200
    history_data = response.json()
    assert history_data["total_changes"] > 0
    assert history_data["history"][0]["question_no"] == first_q
    assert history_data["history"][0]["new_marks"] == 3

    # 7. Calculate final results
    response = client.post(f"/api/result/calculate/{reg_no}")
    assert response.status_code == 200
    results_data = response.json()
    assert "grade" in results_data
    assert "total_marks" in results_data

    # 8. Command execution via simulator endpoint
    response = client.post("/api/text-command", json={"command": "status"})
    assert response.status_code == 200
    cmd_data = response.json()
    assert "response" in cmd_data
    assert cmd_data["intent"] == "evaluation_status"
    
    print("[OK] End-to-end evaluation flow test PASSED")

def run_all():
    print("=" * 50)
    print("RUNNING API INTEGRATION TESTS (TestClient)")
    print("=" * 50)
    
    test_health()
    test_files()
    test_entire_flow()
    
    print("=" * 50)
    print("[OK] ALL API INTEGRATION TESTS PASSED SUCCESSFULLY!")
    print("=" * 50)

if __name__ == "__main__":
    run_all()

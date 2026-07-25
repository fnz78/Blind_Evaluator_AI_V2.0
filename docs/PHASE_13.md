# 📄 PHASE 13: SECURITY & OPTIMIZATION

## 📋 Purpose of Phase 13
An evaluation assistant used in academic grading environments must be highly secure, fault-tolerant, and performant. Sighted assistants, teachers, and system administrators require assurances that evaluation data cannot be corrupted, invalid marks cannot be entered, and system state is preserved in real time.
Phase 13 focuses on hardening the application, implementing strict evaluation validation rules, preventing database connections from leaking, enabling database rollback protections, auto-saving active session contexts, and providing automated production readiness scripts.

## 🎯 What Was Built
### 1. Unified Validation Engine
Centralized in `backend/evaluation/validation_engine.py`, the validation system serves as the gatekeeper for all evaluation and marks-assignment transactions (`give`, `add`, `reduce`, and `revaluate`). It enforces:
- **Non-Negative Constraints**: Prevents assigning negative marks.
- **Per-Question Section Limits**: Asserts that question marks do not exceed maximum thresholds defined per section and subject (e.g., max 3 for Section A, 5 for Section B, 10 for Section C).
- **Section Ceiling Rules (Best-of-N)**: Calculates active best-of-N totals and blocks any marks operation that would cause a section to exceed its maximum limit (e.g., Section A max 15 marks).
- **Overall Subject Limits**: Ensures the cumulative best-of-N total across all sections stays within the maximum ceiling (typically 60 marks).
- **Evidence-Based Revaluation**: Ensures comparison data (similarity score, student vs. expected answers) exists in the active session prior to allowing revaluation state changes.

### 2. Transaction Integrity & Leak Prevention
Implemented in `backend/db/db_service.py` and backend routes:
- **Connection Safeguards**: Every database query is executed inside a `try-finally` block. This guarantees database connection handles are closed (`db.close()`) immediately after usage, preventing thread leaks or locks.
- **Rollback Protections**: Transactions that perform writes (e.g., saving evaluation details, logs, or final results) are executed with robust error handling and call `db.rollback()` under exceptions to maintain database consistency.
- **Configurable Host & Port Routing**: Read from `backend/config.py`, binding variables `API_HOST = "0.0.0.0"` and `API_PORT = 8000` to allow the API server to dynamically serve endpoints within local subnetworks.

### 3. Session Auto-Save & Recovery
- **Real-Time Database Commits**: Each time a voice command modifies grading data, the backend commits changes directly to the `sessions` and `evaluations` tables.
- **Automatic Session Restore**: If the browser is refreshed or the system crashes, the frontend queries `/api/sessions/{register}` on initialization to reload the exact current question, student profiles, and marked answers.

### 4. Production Readiness & Automation Scripts
- **One-Click Startup**: Added runner scripts in the `scripts/` directory to automate activating virtual environments and executing Uvicorn servers or React Vite servers:
  - **`scripts/run_project.bat` / `scripts/run_project.ps1`**: Orchestrates both servers in separate, persistent terminal windows.
  - **`scripts/run_backend.bat` / `scripts/run_backend.ps1`**: Runs the backend server directly with `--reload`, `--host 0.0.0.0`, and `--port 8000`.
  - **`scripts/run_frontend.bat` / `scripts/run_frontend.ps1`**: Launches the web UI dev server on `http://localhost:5173`.

---

## 🔧 Technical Details & Architectural Design

### Shared Validation Schema: `validation_engine.py`

```python
def validate_marks_change(question_no, new_marks, old_marks=0):
    # 1. Negative check
    if new_marks < 0:
        return False, "Marks cannot be negative.", None
        
    # 2. Per-question section ceiling
    limits = get_section_limits(question_no)
    if new_marks > limits["max_per_question"]:
        return False, f"Question {question_no} cannot exceed {limits['max_per_question']} marks.", None
        
    # 3. Section ceiling with Best-of-N logic applied
    question_marks = session.get("question_marks", {}).copy()
    question_marks[question_no] = new_marks
    section = question_no[0]
    section_total, best_n, section_max = calculate_section_total(section, question_marks)
    if section_total > section_max:
        return False, f"Section {section} would exceed {section_max} marks.", None
        
    # 4. Global subject marks ceiling
    best_n_result = calculate_best_marks(question_marks)
    total = best_n_result["total_marks"]
    total_max = config.get("total_max", 60)
    if total > total_max:
        return False, f"Total marks would exceed {total_max}.", None
        
    return True, None, details
```

### Database Query Execution Flow

```mermaid
graph TD
    A[API Endpoint Request] --> B[db = SessionLocal]
    B --> C{Try Operation}
    C -->|Success| D[db.commit]
    C -->|Exception| E[db.rollback]
    D --> F[Finally block: db.close]
    E --> F[Finally block: db.close]
    F --> G[Return API Response]
```

---

## 📂 Key Modified & New Files
- `backend/evaluation/validation_engine.py`
- `backend/db/db_service.py`
- `backend/config.py`
- `backend/main.py`
- `scripts/run_project.bat` & `scripts/run_project.ps1`
- `scripts/run_backend.bat` & `scripts/run_backend.ps1`
- `scripts/run_frontend.bat` & `scripts/run_frontend.ps1`

## ✅ Completion Status
*   **Centralized Marks Validation Engine**: ✅ Complete (100%)
*   **Database Transaction Leak Prevention**: ✅ Complete (100%)
*   **Session State Auto-Save & Restoration**: ✅ Complete (100%)
*   **One-Click Start Scripts**: ✅ Complete (100%)

**Phase 13: 100% Complete ✅**

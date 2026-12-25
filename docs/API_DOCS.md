# Blind Evaluator V2.0 — API Documentation

Complete reference for all **27 live endpoints** exposed by the FastAPI backend (`backend/app.py`, `backend/api/routes.py`, and `backend/api/export_routes.py`).

## Base URL

```text
<YOUR_API_URL>
```

> **Note:** Interactive OpenAPI documentation is available at `<YOUR_API_URL>/docs` (Swagger UI) and `<YOUR_API_URL>/redoc` (ReDoc) while the backend is running.

## Authentication

No authentication is required by default (designed for offline/local evaluation). For public cloud deployments, restrict `ALLOWED_ORIGINS` and consider adding authentication if handling real student records.

---

## Endpoints Summary (27 Total)

### Health (3)

| Method | Path | Source | Description |
| --- | --- | --- | --- |
| `GET` | `/` | `backend/app.py` | Root service status |
| `GET` | `/health` | `backend/app.py` | Detailed health check (includes file count) |
| `GET` | `/api/health` | `backend/api/routes.py` | API router health check |

### Students & Files (4)

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/api/students` | List all saved students |
| `GET` | `/api/students/{register_number}` | Get a single student by register number |
| `GET` | `/api/files` | List available answer sheets (`.txt`, `.pdf`, `.docx`) |
| `POST` | `/api/files/open` | Open, parse, and load an answer sheet into the active session |

### Session & Evaluation (5)

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/api/session` | Get full active evaluation session state (includes audit history & last answer check) |
| `GET` | `/api/evaluation/{register_number}` | Get questions, marks, and section breakdown for a student |
| `GET` | `/api/evaluation/status/{register_number}` | Get evaluation progress percentage and active question |
| `POST` | `/api/evaluation/marks` | Save or update marks for a question |
| `GET` | `/api/attended/{register_number}` | Get attended vs. unattended question lists |

### Answer Key & Results (4)

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/api/answerkey/{subject}` | Load parsed answer key for a subject |
| `POST` | `/api/answerkey/check` | Compare a student answer with the expected answer key |
| `GET` | `/api/result/{register_number}` | Retrieve saved final Best-of-N result |
| `POST` | `/api/result/calculate/{register_number}` | Calculate and save final Best-of-N result and grade |

### Revaluation (2)

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/api/revaluation/update` | Update marks for a question and record an audit log entry |
| `GET` | `/api/revaluation/history/{register_number}` | Get revaluation audit history for a student |

### Voice, Commands & TTS (6)

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/api/voice/command` | Upload browser audio (`multipart/form-data`, field `audio`), transcribe with Faster-Whisper, detect intent, and execute |
| `POST` | `/api/text-command` | Process a text command directly through normalize → intent → action |
| `POST` | `/api/voice/start` | Mark voice listening state as active |
| `POST` | `/api/voice/stop` | Mark voice listening state as inactive |
| `POST` | `/api/speak` | Speak text on the local backend host via `pyttsx3` |
| `POST` | `/api/speak/stop` | Stop/interrupt active backend `pyttsx3` speech |

### Exports (3)

| Method | Path | Source | Description |
| --- | --- | --- | --- |
| `GET` | `/api/export/excel/{register_number}` | `backend/api/export_routes.py` | Download `.xlsx` report |
| `GET` | `/api/export/pdf/{register_number}` | `backend/api/export_routes.py` | Download `.pdf` result certificate |
| `GET` | `/api/export/html/{register_number}` | `backend/api/export_routes.py` | Printable HTML report |

---

## Request / Response Details (Key Endpoints)

### `GET /health`

```json
{
  "status": "healthy",
  "service": "Blind Evaluator",
  "version": "1.0.0",
  "timestamp": "2026-12-25T10:30:00",
  "database_connected": true,
  "files_available": 7
}
```

### `POST /api/files/open`

Request:

```json
{
  "filename": "student1.docx"
}
```

Response:

```json
{
  "filename": "student1.docx",
  "register_number": "MCA2026001",
  "student_name": "Arun Kumar",
  "subject": "DATA STRUCTURES",
  "questions_found": 17,
  "total_questions": 17,
  "preview": "What is a Stack?..."
}
```

### `POST /api/evaluation/marks`

Request:

```json
{
  "register_number": "MCA2026001",
  "question_no": "A1",
  "section": "A",
  "marks": 3
}
```

Response matches the saved payload (`register_number`, `question_no`, `section`, `marks`).

### `POST /api/answerkey/check`

Request (`student_answer` optional — defaults to active session answer):

```json
{
  "register_number": "MCA2026001",
  "question_no": "A1"
}
```

Response:

```json
{
  "question_no": "A1",
  "student_answer": "...",
  "expected_answer": "...",
  "similarity": 63.78,
  "fuzzy_score": 0,
  "keyword_score": 0,
  "matched_keywords": ["stack", "linear"],
  "missing_keywords": ["lifo"],
  "suggestion": "Good. Suggested marks: 2 (Section A max: 3).",
  "suggested_marks": 2,
  "max_marks": 3,
  "section": "A",
  "skipped": false,
  "is_longer": false,
  "student_word_count": 0,
  "expected_word_count": 0
}
```

### `POST /api/result/calculate/{register_number}`

Response:

```json
{
  "register_number": "MCA2026001",
  "student_name": "Arun Kumar",
  "subject": "DATA STRUCTURES",
  "total_marks": 54,
  "max_marks": 60,
  "percentage": 90.0,
  "grade": "O",
  "grade_description": "Outstanding",
  "section_a_total": 14,
  "section_a_max": 15,
  "section_b_total": 22,
  "section_b_max": 25,
  "section_c_total": 18,
  "section_c_max": 20,
  "section_a_best_used": [3, 3, 3, 3, 2],
  "section_b_best_used": [5, 5, 4, 4, 4],
  "section_c_best_used": [9, 9],
  "evaluated_at": "2026-12-25T10:30:00"
}
```

### `POST /api/revaluation/update`

Request:

```json
{
  "register_number": "MCA2026001",
  "question_no": "A1",
  "new_marks": 2,
  "reason": "Rechecked answer"
}
```

Response:

```json
{
  "register_number": "MCA2026001",
  "question_no": "A1",
  "old_marks": 3,
  "new_marks": 2,
  "reason": "Rechecked answer",
  "similarity": 85,
  "timestamp": "2026-12-25T10:30:00"
}
```

### `POST /api/voice/command`

- Content-Type: `multipart/form-data`
- Form field: `audio` (`.webm` audio blob recorded in the browser)
- Response:

```json
{
  "transcript": "go to question 5",
  "normalized": "go to question 5",
  "intent": "go_to_question",
  "value": 5,
  "response": "Moved to section A. Question A5 ..."
}
```

### `POST /api/text-command`

Request:

```json
{
  "command": "go to question 5"
}
```

Returns the same JSON shape as `POST /api/voice/command`.

### `POST /api/speak`

Request (`rate` and `volume` optional):

```json
{
  "text": "Evaluation completed.",
  "rate": 120,
  "volume": 1.0
}
```

---

## Error Responses

| Status Code | Description |
| --- | --- |
| `200` | Success |
| `400` | Bad Request / validation rule violated |
| `404` | Student, file, result, or answer key not found |
| `500` | Internal server error |

Standard FastAPI error format:

```json
{
  "detail": "Error message description"
}
```

Unhandled exceptions return:

```json
{
  "success": false,
  "error": "Error message",
  "message": "Internal server error occurred"
}
```

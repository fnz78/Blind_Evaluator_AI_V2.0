# Blind Evaluator AI - API Documentation

## Base URL

```text
http://localhost:8000/api
```

## Authentication

No authentication required (offline system).

---

## 📋 Endpoints Summary

| Method | Endpoint                                | Description         |
| ------ | --------------------------------------- | ------------------- |
| GET    | `/health`                             | Health check        |
| GET    | `/api/files`                          | List answer sheets  |
| POST   | `/api/files/open`                     | Open answer sheet   |
| GET    | `/api/students`                       | List all students   |
| GET    | `/api/students/{register}`            | Get student details |
| GET    | `/api/evaluation/{register}`          | Get evaluation      |
| GET    | `/api/evaluation/status/{register}`   | Get progress        |
| POST   | `/api/evaluation/marks`               | Save marks          |
| GET    | `/api/attended/{register}`            | Attended questions  |
| GET    | `/api/result/{register}`              | Get result          |
| POST   | `/api/result/calculate/{register}`    | Calculate result    |
| GET    | `/api/answerkey/{subject}`            | Get answer key      |
| POST   | `/api/answerkey/check`                | Check answer        |
| POST   | `/api/revaluation/update`             | Revaluate           |
| GET    | `/api/revaluation/history/{register}` | Get history         |
| GET    | `/api/export/excel/{register}`        | Export Excel        |
| GET    | `/api/export/pdf/{register}`          | Export PDF          |
| GET    | `/api/export/html/{register}`         | Print report        |

---

## 🔍 Endpoint Details

### 1. Health Check

**Endpoint:** `GET /health`

**Response:**

```json
{
  "status": "healthy",
  "timestamp": "2026-07-14T10:30:00",
  "service": "Blind Evaluator AI"
}
```

---

### 2. List Files

**Endpoint:** `GET /api/files`

**Response:**

```json
{
  "files": [
    {
      "filename": "student1.docx",
      "path": "D:\\data\\answer_sheets\\student1.docx",
      "size": 25054,
      "modified_time": "2026-06-28T15:45:43",
      "extension": ".docx"
    }
  ],
  "total": 7,
  "latest_file": "student7.txt"
}
```

---

### 3. Open File

**Endpoint:** `POST /api/files/open`

**Request:**

```json
{
  "filename": "student3.txt"
}
```

**Response:**

```json
{
  "filename": "student3.txt",
  "register_number": "MCA2026003",
  "student_name": "Priya Nair",
  "subject": "DATA STRUCTURES",
  "questions_found": 17,
  "total_questions": 17,
  "preview": "What is a Stack?..."
}
```

---

### 4. Get Evaluation

**Endpoint:** `GET /api/evaluation/{register}`

**Response:**

```json
{
  "register_number": "MCA2026003",
  "student_name": "Priya Nair",
  "subject": "DATA STRUCTURES",
  "questions": [
    {
      "index": 1,
      "question_no": "A1",
      "section": "A",
      "question": "What is a Stack?",
      "answer": "Stack is a linear data structure...",
      "marks": 3,
      "max_marks": 3
    }
  ],
  "total_marks": 3,
  "max_marks": 60,
  "section_breakdown": {"A": 3, "B": 0, "C": 0},
  "is_finished": false
}
```

---

### 5. Save Marks

**Endpoint:** `POST /api/evaluation/marks`

**Request:**

```json
{
  "register_number": "MCA2026003",
  "question_no": "A1",
  "section": "A",
  "marks": 3
}
```

**Response:**

```json
{
  "register_number": "MCA2026003",
  "question_no": "A1",
  "section": "A",
  "marks": 3
}
```

---

### 6. Check Answer

**Endpoint:** `POST /api/answerkey/check`

**Request:**

```json
{
  "register_number": "MCA2026003",
  "question_no": "A1"
}
```

**Response:**

```json
{
  "question_no": "A1",
  "student_answer": "Stack is a linear data structure...",
  "expected_answer": "A stack is a linear data structure...",
  "similarity": 85.0,
  "fuzzy_score": 87.0,
  "keyword_score": 80.0,
  "matched_keywords": ["stack", "linear", "LIFO"],
  "missing_keywords": ["push", "pop"],
  "suggestion": "Excellent. Full marks recommended.",
  "suggested_marks": 3,
  "max_marks": 3,
  "section": "A",
  "skipped": false
}
```

---

### 7. Calculate Result

**Endpoint:** `POST /api/result/calculate/{register}`

**Response:**

```json
{
  "register_number": "MCA2026003",
  "student_name": "Priya Nair",
  "subject": "DATA STRUCTURES",
  "total_marks": 45,
  "max_marks": 60,
  "percentage": 75.0,
  "grade": "B",
  "grade_description": "Very Good",
  "section_a_total": 12,
  "section_a_max": 15,
  "section_b_total": 20,
  "section_b_max": 25,
  "section_c_total": 13,
  "section_c_max": 20,
  "evaluated_at": "2026-07-14T10:30:00"
}
```

---

### 8. Revaluate

**Endpoint:** `POST /api/revaluation/update`

**Request:**

```json
{
  "register_number": "MCA2026003",
  "question_no": "A1",
  "new_marks": 2,
  "reason": "Rechecked answer"
}
```

**Response:**

```json
{
  "register_number": "MCA2026003",
  "question_no": "A1",
  "old_marks": 3,
  "new_marks": 2,
  "reason": "Rechecked answer",
  "similarity": 85,
  "timestamp": "2026-07-14T10:30:00"
}
```

---

### 9. Export Excel

**Endpoint:** `GET /api/export/excel/{register}`

**Response:** Excel file download (`.xlsx`)

---

### 10. Export PDF

**Endpoint:** `GET /api/export/pdf/{register}`

**Response:** PDF file download (`.pdf`)

---

## 📋 Error Responses

| Status Code | Description  |
| ----------- | ------------ |
| 200         | Success      |
| 400         | Bad Request  |
| 404         | Not Found    |
| 500         | Server Error |

**Error Response Format:**

```json
{
  "detail": "Error message description"
}
```

---

## 🔗 Swagger Documentation

Access interactive API docs at:

```text
http://localhost:8000/docs
```

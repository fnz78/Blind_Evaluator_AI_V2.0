# PHASE 9 — Answer Key & Smart Reading Engine

## Blind Evaluator AI

---

## Overview

Phase 9 adds answer key comparison and smart reading features to help blind teachers evaluate student answers more effectively.

---

## Purpose

The main goal of Phase 9 is to:

- Compare student answers with expected answers
- Show only attended questions (skip unattended)
- Provide similarity scores for answers
- Auto-load answer keys by subject
- Guide new users with voice welcome

---

## Features Implemented

### 1. Answer Key Engine

| Feature           | Description                         |
| ----------------- | ----------------------------------- |
| Auto-Load         | Loads answer key based on subject   |
| Manual Load       | Fallback command`load answer key` |
| Subject Detection | Extracts from answer sheet          |

### 2. Similarity Matching

| Feature          | Description                       |
| ---------------- | --------------------------------- |
| RapidFuzz        | Fuzzy string matching             |
| Similarity Score | Percentage match                  |
| Suggestion       | Full marks, Partial, Review, Poor |
| Rounding         | 2 decimal places                  |

### 3. Attended Questions

| Feature          | Description                      |
| ---------------- | -------------------------------- |
| Show Attended    | Only questions student attempted |
| Skip Detection   | Detects blank/skipped answers    |
| Section Grouping | Groups by A, B, C                |
| Command          | `attended questions`           |

### 4. Check Answer

| Feature         | Description           |
| --------------- | --------------------- |
| Expected Answer | Shows expected answer |
| Student Answer  | Shows student answer  |
| Similarity      | Percentage match      |
| Suggestion      | Marks recommendation  |
| Command         | `check answer`      |

### 5. Voice Guide

| Feature        | Description            |
| -------------- | ---------------------- |
| Auto-Welcome   | Speaks on first launch |
| Categories     | Grouped commands       |
| "more" Command | Next category          |
| Help           | `help` command       |

---

## Commands Added

| Command                | Purpose                       |
| ---------------------- | ----------------------------- |
| `attended questions` | Show attempted questions      |
| `attended summary`   | Detailed overview             |
| `check answer`       | Compare with answer key       |
| `load answer key`    | Manual load (auto-load works) |
| `section marks`      | Section-wise totals           |

---

## Files Created/Modified

### New Files

| File                                        | Purpose                |
| ------------------------------------------- | ---------------------- |
| `backend/parser/answer_key_parser.py`     | Parse answer key files |
| `backend/evaluation/answer_key_engine.py` | Core answer key logic  |
| `backend/config.py`                       | Dynamic configuration  |
| `PHASE_9_COMPLETE.md`                     | Documentation          |

### Modified Files

| File                                       | Changes               |
| ------------------------------------------ | --------------------- |
| `backend/voice/action_engine.py`         | New intents           |
| `backend/voice/intent_engine.py`         | New command detection |
| `backend/voice/command_aliases.py`       | New aliases           |
| `backend/voice/session_state.py`         | New session keys      |
| `backend/voice/text_to_speech.py`        | TTS memory fix        |
| `backend/voice/local_voice_assistant.py` | Auto-welcome guide    |
| `backend/parser/question_parser.py`      | Blank answer handling |

---

## Source Code Implementations

### `backend/parser/answer_key_parser.py`

```python
import re

def parse_answer_key(text):
    """
    Parse answer key file - extracts Question + Answer pairs
    Handles section headers gracefully
    """
    answer_key = {}
  
    # ============================================
    # CLEAN TEXT - Remove section headers
    # ============================================
  
    lines = text.split('\n')
    cleaned_lines = []
  
    for line in lines:
        line_stripped = line.strip()
        # Skip lines that are just separators or section headers
        if line_stripped and not line_stripped.startswith('===') and not line_stripped.startswith('---'):
            # Skip lines with "SECTION" or "Each question"
            if 'SECTION' not in line_stripped.upper() and 'Each question' not in line_stripped:
                cleaned_lines.append(line)
  
    text = '\n'.join(cleaned_lines)
  
    # ============================================
    # EXTRACT QUESTION-ANSWER PAIRS
    # ============================================
  
    pattern = re.compile(
        r"Question\s+([A-Z]?\d+)\s*:?\s*(.*?)(?=Question\s+[A-Z]?\d+\s*:|$)",
        re.DOTALL | re.IGNORECASE
    )
  
    matches = pattern.findall(text)
  
    for question_no, content in matches:
        content = content.strip()
      
        # Remove "Answer:" label if present
        if 'Answer:' in content:
            parts = content.split('Answer:', 1)
            answer_text = parts[1].strip() if len(parts) > 1 else content
        else:
            answer_text = content
      
        # Clean answer text - remove extra spaces, newlines
        if answer_text:
            answer_text = ' '.join(answer_text.split())
      
        if question_no and answer_text:
            answer_key[question_no] = answer_text
  
    return answer_key
```

### `backend/evaluation/answer_key_engine.py` (Core Logic Snippets)

```python
from rapidfuzz import fuzz
from backend.voice.session_state import session
from backend.config import get_subject_config, ANSWER_KEY_DIR

# ... (omitted file loading utilities) ...

def compare_answer(student_answer, expected_answer):
    """Compare student answer with expected answer"""
  
    # Handle empty answers (skipped questions)
    if not student_answer or student_answer.strip() == "":
        return {
            "similarity": 0,
            "suggestion": "Question was skipped. No answer given.",
            "skipped": True
        }
  
    if not expected_answer:
        return {
            "similarity": 0,
            "suggestion": "No answer key available for this question.",
            "skipped": False
        }
  
    # Calculate similarity
    similarity = fuzz.ratio(student_answer.lower(), expected_answer.lower())
  
    # Generate suggestion based on similarity
    if similarity >= 80:
        suggestion = "Excellent. Full marks recommended."
    elif similarity >= 60:
        suggestion = "Good. Partial marks suggested."
    elif similarity >= 40:
        suggestion = "Average. Needs review before marking."
    else:
        suggestion = "Poor. Please review carefully."
  
    return {
        "similarity": similarity,
        "suggestion": suggestion,
        "skipped": False
    }

def check_question(question_no):
    """Check a specific question against answer key"""
  
    # Get student answer from session
    questions = session.get("parsed_questions", [])
    student_answer = ""
  
    for q in questions:
        if q.get("question_no") == question_no:
            student_answer = q.get("answer", "")
            break
  
    if not student_answer:
        return {
            "error": True,
            "message": f"No answer found for question {question_no}",
            "skipped": True
        }
  
    # Get answer key
    answer_key = session.get("answer_key", {})
    expected_answer = answer_key.get(question_no, "")
  
    if not expected_answer:
        return {
            "error": True,
            "message": f"No answer key found for question {question_no}",
            "skipped": False
        }
  
    # Compare
    result = compare_answer(student_answer, expected_answer)
  
    return {
        "question_no": question_no,
        "expected_answer": expected_answer[:200] + "..." if len(expected_answer) > 200 else expected_answer,
        "student_answer": student_answer[:200] + "..." if len(student_answer) > 200 else student_answer,
        "similarity": round(result["similarity"], 2),  # ← ROUND TO 2 DECIMALS
        "suggestion": result["suggestion"],
        "skipped": result["skipped"]
    }
```

### `backend/config.py` (Subject Configuration Snippet)

```python
SUBJECT_CONFIG = {
    "DATA STRUCTURES": {
        "answer_key_file": "data_structures_answer_key.txt",
        "section_a_max": 15,
        "section_b_max": 25,
        "section_c_max": 20,
        "total_max": 60,
        "section_a_count": 7,
        "section_b_count": 7,
        "section_c_count": 3,
        "best_a": 5,
        "best_b": 5,
        "best_c": 2,
        "per_question_a": 3,
        "per_question_b": 5,
        "per_question_c": 10
    },
    # ... other subjects configured similarly
}
```

---

## Test Cases

### Test 1: File Loading

| Step | Command         | Expected              |
| ---- | --------------- | --------------------- |
| 1    | `scan files`  | Lists files           |
| 2    | `open file 4` | Opens Rajesh Kumar    |
| 3    | `read file`   | Loads student details |

**✅ PASS**

### Test 2: Attended Questions

| Step | Command                | Expected       |
| ---- | ---------------------- | -------------- |
| 4    | `attended questions` | 10/17 attended |

**Expected Output:**
Attended 10 out of 17 questions. Percentage: 58.82 percent.
Section A: A1, A2, A4, A5, A6. Section B: B1, B3, B4, B5. Section C: C1.
Skipped 7 questions: A3, A7, B2, B6, B7, C2, C3.

text

**✅ PASS**

### Test 3: Check Answer

| Step | Command          | Expected         |
| ---- | ---------------- | ---------------- |
| 5    | `question A1`  | Go to A1         |
| 6    | `check answer` | Shows comparison |

**Expected Output:**
Question A1. Expected: A stack is a linear data structure...
Student: A stack is a linear data structure...
Similarity: 57.14%. Average. Needs review before marking.

text

**✅ PASS**

### Test 4: Help Guide

| Step | Command                | Expected           |
| ---- | ---------------------- | ------------------ |
| 7    | `help` (first time)  | Welcome guide      |
| 8    | `help` (second time) | Command categories |
| 9    | `more`               | Next category      |

**✅ PASS**

---

## Testing Results

| Test                 | Result            |
| -------------------- | ----------------- |
| Answer Key Loading   | ✅ Passed         |
| Attended Questions   | ✅ Passed (10/17) |
| Check Answer         | ✅ Passed         |
| Similarity Rounding  | ✅ Passed         |
| Auto-Welcome         | ✅ Passed         |
| Help Guide           | ✅ Passed         |
| Stop Command         | ✅ Passed         |
| TTS Memory Fix       | ✅ Passed         |
| Subject Detection    | ✅ Passed         |
| Software Engineering | ✅ Passed         |

---

## Integration with Phase 10

Phase 10 (Revaluation) will use:

```python
from backend.evaluation.answer_key_engine import check_question, compare_answer

# When revaluating, show evidence
result = check_question(question_no)
if result["similarity"] < 40:
    print("Student answer was poor, review needed")
```

Status
PHASE 9: COMPLETE ✅

| Item               | Status      |
| ------------------ | ----------- |
| Development        | ✅ Complete |
| Testing            | ✅ Complete |
| Documentation      | ✅ Complete |
| Ready for Phase 10 | ✅ Yes      |

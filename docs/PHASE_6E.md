# Phase 6E – Evaluation Summary Engine

## Purpose

Phase 6E introduces the Evaluation Summary Engine for the Blind Evaluator System.

This phase allows a blind teacher to hear a complete spoken summary of the evaluation completed so far without manually navigating through every question.

The system reads evaluated questions, assigned marks, and the current total score through Text-to-Speech.

---

## Why This Phase Exists

During evaluation, a blind teacher may want to know:

* Which questions have already been evaluated
* Marks assigned to each question
* Current total marks
* Evaluation progress

Without this phase, the teacher would need to navigate question by question and request marks individually.

Phase 6E provides a quick voice-accessible overview of the evaluation.

---

## Features

### Evaluation Summary

The system can:

* Read student details
* Read evaluated question numbers
* Read marks assigned to each question
* Read current total marks
* Read maximum possible marks

### Voice Command Support

Supported command:

* report

The command generates a spoken evaluation summary.

---

## Workflow

Teacher says:

report

↓

Intent Engine detects:

report

↓

Action Engine loads:

* Student information
* Question marks
* Total marks
* Maximum marks

↓

Summary is generated

↓

Text-to-Speech reads the summary

---

## Example Output

Student Arun Kumar.

Register number MCA2026001.

Question A1. 3 marks.

Question A2. 2 marks.

Question B1. 5 marks.

Question B6. 4 marks.

Question C1. 7 marks.

Total marks are 21 out of 60.

---

## Files Modified

### Intent Engine

Responsible for:

* Detecting report command
* Mapping aliases
* Returning report intent

**Code implemented in `intent_engine.py`:**
```python
    if command.startswith("summary"):
        return ("summary",0)
    if command.startswith("report"):
        return ("summary",0)

    # STRICT COMMANDS mapping
    "summary":"summary",
    "report":"summary",
```

### Action Engine

Responsible for:

* Building evaluation summary
* Reading student information
* Reading question marks
* Reading total marks
* Returning spoken response

**Code implemented in `action_engine.py`:**
```python
    # --------------------------------
    # READ SUMMARY
    # --------------------------------

    if intent == "summary":

        student_name = session.get(
            "student_name",
            "Unknown Student"
        )

        register_number = session.get(
            "register_number",
            "Unknown Register Number"
        )

        question_marks = session.get(
            "question_marks",
            {}
        )

        if not question_marks:

            return (
            "No questions have been evaluated yet"
            )

        response = (
            f"Student {student_name}. "
            f"Register number "
            f"{register_number}. "
        )

        for question_no, marks in question_marks.items():
            response += (
                f"Question {question_no}. "
                f"{marks} marks. "
            )

        response += (
            f"Total marks are "
            f"{session['total_marks']} "
            f"out of "
            f"{session['maximum_marks']}."
        )

        session["last_spoken"] = response
        session["last_mode"] = "summary"

        return response
```

### Command Aliases

**Code implemented in `command_aliases.py`:**
```python
    "summary":[
        "summary",
        "read summary",
        "evaluation summary",
        "marks summary",
        "result summary",
        "report",
        "read report",
        "evaluation report",
        "smmrry","smmry",
        "summary report"
    ],
```

### Help Command

Updated to include:

report

**Code updated in `action_engine.py`:**
```python
    if intent == "help":
        return (
            # ...
            " For Evaluation. "
            "where am i. current question. status. report. "
            # ...
        )
```

---

## Testing

### Test Case 1

Command:

report

Expected:

System reads complete evaluation summary.

---

### Test Case 2

Condition:

No marks assigned.

Command:

report

Expected:

System informs that no questions have been evaluated yet.

---

### Test Case 3

Condition:

Marks recovered from database.

Command:

report

Expected:

Recovered marks appear in summary.

---

### Test Case 4

Condition:

Multiple evaluated questions.

Command:

report

Expected:

All evaluated questions and marks are read correctly.

---

## Expected Outcome

After Phase 6E:

The teacher can request a complete evaluation summary at any time during evaluation.

This improves accessibility and reduces navigation effort.

---

## CPU Optimization

Phase 6E uses data already stored in session memory.

The system:

* Does not reopen files
* Does not reparse answer sheets
* Does not rerun OCR

Only existing session data is read.

This keeps CPU usage extremely low.

---

## Common Errors

### Report Command Not Detected

Cause:

Speech recognition variation.

Solution:

Use:

report

instead of longer commands.

---

### Empty Summary

Cause:

No marks assigned.

Solution:

Evaluate at least one question before requesting a report.

---

### Incorrect Marks

Cause:

Question marks not saved properly.

Solution:

Verify marks are stored in session and database recovery is functioning.

---

## Integration With Next Phase

Phase 6E prepares the system for:

Phase 7 – Evaluation Completion Workflow

Phase 7 will introduce:

* finish evaluation
* complete evaluation
* end evaluation

and generate the final evaluation completion summary before result calculation in Phase 8.

---

## Phase Status

Completed

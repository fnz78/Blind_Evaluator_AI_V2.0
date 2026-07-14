# Phase 6D – Evaluation Status & Accessibility Commands


## Purpose To build this 

Phase 6D introduces accessibility-focused evaluation commands that help a blind teacher quickly understand their current evaluation position, progress, and marks without manually navigating through questions.

This phase improves usability by providing spoken status information during answer paper evaluation.

---

# Objectives

The system should allow a blind evaluator to:

* Know their current location in the answer sheet
* Know the current question being evaluated
* Check evaluation progress
* Check marks awarded to the current question
* Check total marks awarded so far

---

# Features Implemented

## 1. Where Am I

Provides complete navigation context.

The system announces:

* Current section
* Current question number
* Current marks awarded

Example:

You are in Section B. Question B6. Current marks are 4.

---

## 2. Current Question

Provides quick access to the current question location.

The system announces:

* Current section
* Current question number

Example:

You are currently at Section B. Question B6.

---

## 3. Evaluation Status

Provides evaluation progress.

The system calculates:

* Number of evaluated questions
* Total questions
* Percentage completed

Example:

Completed 5 out of 16 questions. Progress is 31.25 percent.

---

## 4. Show Marks

Provides marks of the current question.

Example:

Current marks are 4.

---

## 5. Show Total Marks

Provides cumulative marks awarded throughout evaluation.

Example:

Total marks are 21 out of 60.

---

# Accessibility Benefits

This phase improves accessibility by allowing blind teachers to:

* Stay oriented during evaluation
* Avoid losing track of position
* Monitor progress without visual feedback
* Verify marks at any time
* Reduce navigation confusion

---

# Workflow

Open Answer Sheet

↓

Read Question

↓

Evaluate Question

↓

Assign Marks

↓

Use Accessibility Commands

* Where Am I
* Current Question
* Evaluation Status
* Show Marks
* Show Total Marks

↓

Continue Evaluation

---

# Input Commands

Supported command categories:

### Navigation Status

* Where Am I
* Current Question

### Evaluation Progress

* Evaluation Status

### Marks Information

* Show Marks
* Show Total Marks

---

# Expected Outputs

### Where Am I

Returns:

* Section
* Question Number
* Current Marks

### Current Question

Returns:

* Section
* Question Number

### Evaluation Status

Returns:

* Completed Questions
* Total Questions
* Progress Percentage

### Show Marks

Returns:

* Current Question Marks

### Show Total Marks

Returns:

* Running Total Marks

---

# Testing Performed

## Test 1

Verify current location information.

Expected:

System announces section, question number, and marks.

Result:

Passed

---

## Test 2

Verify current question information.

Expected:

System announces section and question number.

Result:

Passed

---

## Test 3

Verify evaluation progress.

Expected:

System announces completed questions and percentage.

Result:

Passed

---

## Test 4

Verify current marks.

Expected:

System announces current question marks.

Result:

Passed

---

## Test 5

Verify total marks.

Expected:

System announces total awarded marks.

Result:

Passed

---

# Files Updated

* intent_engine.py
* action_engine.py
* session_state.py

---

# Phase Completion Status

Phase 6D Completed Successfully

Core accessibility commands are operational and integrated with the evaluation workflow.

---

# Next Phase

Phase 6E – Evaluation Summary Engine

Upcoming functionality:

* Read Summary
* Marks Summary
* Evaluation Summary
* Spoken Evaluation Report
* Voice Accessible Result Overview

This phase will provide a complete spoken summary of all evaluated questions and marks before evaluation completion.

---

# Modified Code

## `backend/voice/intent_engine.py`

```python
    if "location" in command:
        return ("where_am_i",0)
    if "current" in command:
        return ("current_question",0)
    if "status" in command:
        return ("evaluation_status",0)
```

```python
    STRICT_COMMANDS = { 
        # ... existing commands ...
        "location": "where_am_i",
        "current": "current_question",
        "status": "evaluation_status",
        "show": "show_marks", 
        "total": "show_total_marks",
        # ...
    }
```

## `backend/voice/action_engine.py`

```python
    # --------------------------------
    # SHOW MARKS
    # --------------------------------

    if intent == "show_marks":

        return (
            f"Current marks are "
            f"{session['current_marks']}"
        )

    # --------------------------------
    # SHOW TOTAL MARKS
    # --------------------------------

    if intent == "show_total_marks":

        if session["maximum_marks"] == 0:
            return (
                "No answer sheet is currently loaded "
                "please open a file first"
            )

        return (
            f"Total marks are "
            f"{session['total_marks']} "
            f"out of "
            f"{session['maximum_marks']}"
        )

    # --------------------------------
    # CURRENT QUESTION
    # --------------------------------

    if intent == "current_question":

        questions = session.get(
            "parsed_questions",
            []
        )

        if not questions:
            return "No questions loaded"

        current_index = session["current_question"] - 1
        current_question = questions[current_index]

        question_no = current_question["question_no"]
        section = current_question["section"]

        return (
            f"You are currently at "
            f"section {section}. "
            f"Question {question_no}"
        )

    # --------------------------------
    # WHERE AM I
    # --------------------------------

    if intent == "where_am_i":

        questions = session.get(
            "parsed_questions",
            []
        )

        if not questions:
            return "No questions loaded"

        current_index = session["current_question"] - 1
        current_question = questions[current_index]

        question_no = current_question["question_no"]
        section = current_question["section"]

        marks = session["question_marks"].get(question_no, 0)

        return (
            f"You are in section "
            f"{section}. "
            f"Question "
            f"{question_no}. "
            f"Current marks are "
            f"{marks}"
        )

    # --------------------------------
    # EVALUATION STATUS
    # --------------------------------

    if intent == "evaluation_status":

        questions = session.get(
            "parsed_questions",
            []
        )

        if not questions:
            return "No questions loaded"

        total_questions = len(questions)
        completed_questions = len(session["question_marks"])

        percentage = round(
            (completed_questions / total_questions) * 100,
            2
        )

        return (
            f"Completed "
            f"{completed_questions} "
            f"out of "
            f"{total_questions} "
            f"questions. "
            f"Progress is "
            f"{percentage} percent"
        )
```

## `backend/voice/commands.py`

```python
    # Evaluation Awareness
    "where_am_i",
    "current_question",
    "evaluation_status",

    # Marks
    "give_marks",
    "show_marks",
    "show_total_marks",
```

## `backend/voice/command_aliases.py`

```python
    "where_am_i": [
        "location", "loc", "locate", "locashan", "locashion", "locotion", 
        "locaation", "locaton", "locashun", "lokation", "lokeshan", "where am i",
        "look care of them", "lock care of them", "look at them", "locate them",
        "local them", "where", "okay then", "lok cares sen", "lok cares gen",
        "my location"
    ],

    "current_question": [
        "current", "current", "currant", "curent", "curent question", 
        "carent", "parent", "karent", "current"
    ],

    "evaluation_status": [
        "status", "status of evaluation", "evaluation status", "stattus",
        "stat us", "sta tus", "that us", "that s"
    ],

    "show_marks": [
        "show marks", "show", "current marks", "sho", "showe", "shoo", 
        "shosho", "shoa", "shoh", "shaw", "showe", "shoo", "shaw", "shoa",
        "chow chow marks", "chow markz", "howz", "how marks", "zow zow marks", 
        "zow mark", "tshow", "show marks", "dshow", "d show marks", "shew marks", 
        "shew mark", "shoe marks", "shoe mark", "sha marks", "sha mark", 
        "shi marks", "shi mark", "shu marks", "shu mark", "shew shoes", "shu",
        "sho mark", "asho marks", "eshoww marks", "showw mark", "shouw marks", 
        "houw marks", "chow marks", "ashoa mark", "eshoow marks", "shoow mark", 
        "sh sho", "shwsh", "mksh", "mrksh", "mks", "shw mk", "shw mrk",
        "shoow marks", "shooow marks", "showw marks", "showww marks", "shwoow mark"
    ],

    "show_total_marks": [
        "show total marks", "total", "short total marks", "total marks", 
        "totl", "totall", "totalss", "totall marks", "todd pedal", "lol", 
        "lol i ", "mortal lakhs", "dot hill", "thought held", "shore total march",
        "shaw note that mark", "sho total marks", "shaw total marks", 
        "shoa total marks", "shoo total marks", "show totl marks", 
        "show totul marks", "show totle marks", "show tottle marks", 
        "show totals marks", "sho totl marks", "shaw totl marks", "sho", 
        "chow total marks", "sow total marks", "zhow total marks", 
        "show total marksd", "show total marks", "chow totl marks", 
        "sow totl marks", "show totall mark", "toetal marks", "tutal marks", 
        "tawtal marks", "towtal marks", "tewtal marks", "toetal mark", 
        "tutal mark", "tawtal mark", "towtal mark", "tewtal mark", "toetal", 
        "tutal", "tawtal", "towtal", "tewtal", "todal marks", "todal mark", 
        "toral marks", "toral mark", "tobal marks", "tobal mark", "togal marks", 
        "togal mark", "tofal marks", "tofal mark", "toval marks", "toval mark", 
        "totl marks", "tol marks", "tohl marks", "toal marks", "totl mark", 
        "tol mark", "tohl mark", "toal mark", "toll mark", "toll marks", 
        "tole mark", "tole marks", "total marcs", "total maks", "total marck", 
        "total marg", "total mard", "total marf", "total markss", "ttotal markz", 
        "ttotal markes", "ttotal markis", "ttotal marcus", "ttoted marks", 
        "totem marks", "totem mark", "show tot marks", "sho tot marks", 
        "show tot mark", "sho tot mark", "show tote marks", "sho tote marks", 
        "show tote mark", "show totl mark", "sho totl mark", "show totall mark",
        "ssho totall marks", "mortal marks", "mortal march", "mortal lakh", 
        "portal marks", "portal mark", "chortle marks", "chortle mark", 
        "coastal marks", "coastal mark", "hostel marks", "hostel mark", 
        "postal marks", "postal mark", "total lakh", "total lac", 
        "total lac marks", "sh tot", "sh totl", "sh tot mk", "sh tot mrk", 
        "tot mk", "tot mrk", "tot mkst tl mk", "ttl mrk", "ttl mks stm sht tls",
        "htot mk", "tot mkt", "tl mk", "shoow total marks", "shooow total marks",
        "show tootal marks", "show totaall marks", "show total marks", 
        "sshow total marrrks", "shoow totall marks", "show totall markss", 
        "showw total marks", "show totaal marks"
    ]
```

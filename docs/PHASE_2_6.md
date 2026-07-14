# PHASE 2.6 — MARKS ENGINE + CONFIRMATION SYSTEM

## Blind Evaluator AI

---

# 1. OVERVIEW

Phase 2.6 builds the **Marks Management Engine** for Blind Evaluator AI.

This phase transforms the voice assistant from a simple command listener into a real evaluation assistant capable of:

* storing marks
* adding marks
* reducing marks
* tracking total marks
* handling question-wise evaluation
* confirming risky actions
* maintaining evaluation session state

This phase is fully integrated with:

* Phase 2 → Voice Infrastructure
* Phase 2.5 → Intelligent Voice Understanding

---

# 2. PURPOSE

The main goal of Phase 2.6 is to create a safe and accessible evaluation workflow for blind or partially blind teachers.

The system now supports:

✅ give marks
✅ add marks
✅ reduce marks
✅ total marks calculation
✅ question-wise marks tracking
✅ confirmation before saving marks
✅ spoken feedback
✅ continuous evaluation session management

---

# 3. WHY THIS PHASE EXISTS

Without Phase 2.6:

❌ marks cannot be managed safely
❌ accidental marks changes may occur
❌ total marks cannot be tracked
❌ no evaluation session exists
❌ no scalable evaluation workflow exists

This phase introduces the real evaluation logic required before:

* OCR
* file reading
* SQLite storage
* report generation
* Excel export

---

# 4. FINAL ARCHITECTURE FLOW

```text
Teacher Speaks
      ↓
Speech-To-Text (Vosk)
      ↓
Intent Engine
      ↓
Fuzzy Matching
      ↓
Action Engine
      ↓
Session State Updated
      ↓
Marks Engine
      ↓
Voice Feedback
      ↓
Teacher Hears Confirmation
```

---

# 5. FEATURES IMPLEMENTED

## Navigation

* next question
* previous question
* repeat question

## Marks Commands

* give marks
* add marks
* reduce marks
* show current marks
* show total marks

## Safety Features

* yes/no confirmation
* invalid marks protection
* negative marks prevention
* max marks validation

## Accessibility Features

* spoken confirmations
* pause-friendly speech
* non-rushing voice
* continuous voice loop

---

# 6. FINAL FOLDER STRUCTURE

```text
blind-evaluator/
│
├── backend/
│   │
│   ├── voice/
│   │   │
│   │   ├── local_voice_assistant.py
│   │   ├── speech_to_text.py
│   │   ├── text_to_speech.py
│   │   ├── intent_engine.py
│   │   ├── fuzzy_matcher.py
│   │   ├── marks_parser.py
│   │   ├── action_engine.py
│   │   ├── session_state.py
│   │   └── command_aliases.py
│
├── models/
│   └── vosk-model/
│
├── tests/
│   ├── test_phase26.py
│   ├── test_voice.py
│   ├── test_tts.py
│   └── test_mic.py
│
├── requirements.txt
│
└── README.md
```

---

# 7. CORE FILE RESPONSIBILITIES

## local_voice_assistant.py

Controls:

* voice loop
* command listening
* response speaking
* command execution

---

## session_state.py

Stores:

* current question
* current marks
* question-wise marks
* total marks
* pending confirmations

---

## action_engine.py

Handles:

* marks logic
* add/reduce logic
* validation
* confirmation flow
* navigation logic

---

## intent_engine.py

Detects:

* user intent
* marks values
* command types
* fuzzy speech matches

---

## fuzzy_matcher.py

Improves:

* accent tolerance
* command recovery
* fuzzy hearing
* non-perfect pronunciation handling

---

## command_aliases.py

Contains:

* command variations
* alternate pronunciations
* common misheard phrases

---

# 8. FINAL COMMANDS

## Navigation

| Command  | Purpose                   |
| -------- | ------------------------- |
| next     | move to next question     |
| previous | move to previous question |
| repeat   | repeat current question   |

---

## Marks Commands

| Command      | Example          |
| ------------ | ---------------- |
| give marks   | give 5 marks     |
| add marks    | add 2 marks      |
| reduce marks | reduce 1 mark    |
| show marks   | show marks       |
| total marks  | show total marks |

---

## Confirmation Commands

| Command | Purpose        |
| ------- | -------------- |
| yes     | confirm action |
| no      | cancel action  |

---

## System Commands

| Command | Purpose        |
| ------- | -------------- |
| help    | list commands  |
| stop    | stop assistant |

---

# 9. MARKS ENGINE LOGIC

## Give Marks

```text
give 5 marks
```

Result:

```text
Question marks become 5
```

---

## Add Marks

If current marks are 5:

```text
add 2 marks
```

Result:

```text
Current marks become 7
```

---

## Reduce Marks

If current marks are 7:

```text
reduce 3 marks
```

Result:

```text
Current marks become 4
```

---

# 10. TOTAL MARKS LOGIC

Example:

```text
Question 1 = 7
Question 2 = 5
Question 3 = 8
```

Total:

```text
20
```

The assistant can speak:

```text
Total marks are 20
```

---

# 11. CONFIRMATION FLOW

Before changing marks:

```text
You want to add 2 marks.
Current marks will become 7.
Say yes or no.
```

If teacher says:

```text
yes
```

System updates marks.

If teacher says:

```text
no
```

Operation cancels safely.

---

# 12. TESTING STEPS

## STEP 1 — Activate Virtual Environment

```bash
venv\Scripts\activate
```

---

## STEP 2 — Run Assistant

```bash
python -m backend.voice.local_voice_assistant
```

---

## STEP 3 — Expected Startup Voice

```text
Blind Evaluator AI system ready
```

---

# 13. TEST COMMANDS

## Test Navigation

Say:

```text
next
```

Expected:

```text
Moved to question 2
```

---

## Test Give Marks

Say:

```text
give 5 marks
```

Expected:

```text
You want to give 5 marks.
Say yes or no.
```

Then say:

```text
yes
```

Expected:

```text
Question 1 marks are 5.
Total marks are 5.
```

---

## Test Add Marks

Say:

```text
add 2 marks
```

Expected:

```text
Current marks will become 7.
Say yes or no.
```

Then say:

```text
yes
```

Expected:

```text
Question 1 marks are 7.
Total marks are 7.
```

---

## Test Reduce Marks

Say:

```text
reduce 3 marks
```

Expected:

```text
Current marks will become 4.
Say yes or no.
```

---

## Test Total Marks

Say:

```text
show total marks
```

Expected:

```text
Total marks are 4
```

---

# 14. COMMON ERRORS + FIXES

## Problem: Commands Heard Incorrectly

Cause:

* accent
* microphone quality
* speaking too fast

Fix:

* use Indian English Vosk model
* speak clearly
* improve aliases
* lower fuzzy threshold carefully

---

## Problem: No Voice Heard

Cause:

* pyttsx3 audio lock

Fix:

* reinitialize engine every speak()

---

## Problem: Wrong Marks Added

Cause:

* incorrect intent detection

Fix:

* improve marks_parser.py
* improve aliases
* improve extract_number()

---

## Problem: Total Marks Incorrect

Cause:

* question marks dictionary not updating

Fix:

Ensure:

```python
session["question_marks"][question_no] = new_marks
```

---

# 15. CPU OPTIMIZATION TIPS

| Optimization          | Benefit            |
| --------------------- | ------------------ |
| small Vosk model      | lower RAM          |
| reinitialize pyttsx3  | stable audio       |
| cooldown after speech | avoids overlap     |
| fuzzy threshold 70    | balanced detection |
| offline processing    | faster response    |

---

# 16. INTEGRATION WITH NEXT PHASE

Phase 2.6 prepares the project for:

# Phase 3 — File Discovery + Answer Reading

Next phase will add:

* PDF reading
* DOCX reading
* TXT reading
* local file discovery
* answer extraction
* answer key opening
* question reading
* OCR preparation

---

# 17. FINAL PHILOSOPHY

```text
Listen
↓
Understand
↓
Confirm
↓
Perform Action
↓
Speak Result
↓
Save Evaluation
```

---

# 18. FINAL STATUS

Phase 2.6 successfully completes:

✅ intelligent marks engine
✅ accessible evaluation flow
✅ safe confirmation system
✅ total marks tracking
✅ modular architecture
✅ scalable evaluation workflow
✅ offline accessibility support
✅ blind-friendly evaluation logic

Blind Evaluator AI is now ready for:

➡️ Phase 3 — File Discovery System

---

# 19. SOURCE CODE

### `backend/voice/session_state.py`
```python
session = {

    # --------------------------------
    # CURRENT QUESTION
    # --------------------------------

    "current_question": 1,

    # --------------------------------
    # CURRENT QUESTION MARKS
    # --------------------------------

    "current_marks": 0,

    # --------------------------------
    # TOTAL MARKS
    # --------------------------------

    "total_marks": 0,

    # --------------------------------
    # QUESTION MARK STORAGE
    # --------------------------------

    "question_marks": {},

    # --------------------------------
    # CONFIRMATION ENGINE
    # --------------------------------

    "pending_action": None,

    "pending_value": 0
}
```

### `backend/voice/command_aliases.py`
```python
COMMAND_ALIASES = {

    # --------------------------------
    # NAVIGATION
    # --------------------------------

    "next": [
        "next",
        "nex",
        "neck",
        "next question",
        "move next"
    ],

    "previous": [
        "previous",
        "go back",
        "back",
        "previews",
        "previous question"
    ],

    "repeat": [
        "repeat",
        "say again",
        "repeat question"
    ],

    # --------------------------------
    # GIVE MARKS
    # --------------------------------

    "give_marks": [
        "give marks",
        "assign marks",
        "set marks",
        "give score"
    ],

    # --------------------------------
    # ADD MARKS
    # --------------------------------

    "add_marks": [
        "add marks",
        "increase marks",
        "plus marks",
        "add score",
        "increase score"
    ],

    # --------------------------------
    # REDUCE MARKS
    # --------------------------------

    "reduce_marks": [
        "reduce marks",
        "minus marks",
        "decrease marks",
        "subtract marks",
        "reduce score"
    ],

    # --------------------------------
    # SHOW MARKS
    # --------------------------------

    "show_marks": [
        "show marks",
        "current marks"
    ],

    # --------------------------------
    # SHOW TOTAL MARKS
    # --------------------------------

    "show_total_marks": [
        "show total marks",
        "total marks",
        "overall marks"
    ],

    # --------------------------------
    # CONFIRMATION
    # --------------------------------

    "yes": [
        "yes",
        "correct",
        "confirm"
    ],

    "no": [
        "no",
        "cancel",
        "wrong"
    ],

    # --------------------------------
    # SYSTEM
    # --------------------------------

    "help": [
        "help",
        "assist",
        "commands"
    ],

    "stop": [
        "stop",
        "stock",
        "stop it",
        "top"
    ]
}
```

### `backend/voice/fuzzy_matcher.py`
```python
from rapidfuzz import fuzz


def search_commands(
    command,
    aliases
):

    best_match = None

    best_score = 0

    for intent, phrases in aliases.items():

        for phrase in phrases:

            score = fuzz.ratio(
                command,
                phrase
            )

            if score > best_score:

                best_score = score

                best_match = intent

    return best_match, best_score
```

### `backend/voice/intent_engine.py`
```python
import re

from backend.voice.command_aliases import (
    COMMAND_ALIASES
)

from backend.voice.fuzzy_matcher import (
    search_commands
)

# --------------------------------
# NUMBER WORDS
# --------------------------------

NUMBER_WORDS = {

    "zero": 0,
    "one": 1,

    "two": 2,
    "to": 2,
    "too": 2,

    "three": 3,

    "four": 4,
    "for": 4,

    "five": 5,

    "six": 6,

    "seven": 7,

    "eight": 8,
    "ate": 8,

    "nine": 9,

    "ten": 10
}


# --------------------------------
# EXTRACT NUMBER
# --------------------------------

def extract_number(command):

    # WORD NUMBERS

    for word, value in NUMBER_WORDS.items():

        if word in command.split():

            return value

    # DIGITS

    match = re.search(r"\d+", command)

    if match:

        return int(match.group())

    return 0


# --------------------------------
# DETECT INTENT
# --------------------------------

def detect_intent(command):

    command = command.lower().strip()

    value = extract_number(command)

    # --------------------------------
    # GIVE MARKS
    # --------------------------------

    if (

        (
            "give" in command
            or "assign" in command
            or "set" in command
        )

        and

        (
            "mark" in command
            or "score" in command
        )

    ):

        return "give_marks", value

    # --------------------------------
    # ADD MARKS
    # --------------------------------

    if (

        (
            "add" in command
            or "increase" in command
            or "plus" in command
        )

        and

        (
            "mark" in command
            or "score" in command
        )

    ):

        return "add_marks", value

    # --------------------------------
    # REDUCE MARKS
    # --------------------------------

    if (

        (
            "reduce" in command
            or "minus" in command
            or "decrease" in command
            or "subtract" in command
        )

        and

        (
            "mark" in command
            or "score" in command
        )

    ):

        return "reduce_marks", value

    # --------------------------------
    # FUZZY COMMAND DETECTION
    # --------------------------------

    best_match, score = search_commands(

        command,
        COMMAND_ALIASES

    )

    print(f"Detected: {best_match}")
    print(f"Score: {score}")

    # --------------------------------
    # SAFER THRESHOLD
    # --------------------------------

    if score >= 72:

        return best_match, value

    return "unknown", 0
```

### `backend/voice/action_engine.py`
```python
from backend.voice.session_state import (
    session
)


def execute_action(intent, value):

    # --------------------------------
    # YES
    # --------------------------------

    if intent == "yes":

        pending = session["pending_action"]

        pending_value = session["pending_value"]

        question_no = session[
            "current_question"
        ]

        old_marks = session[
            "question_marks"
        ].get(question_no, 0)

        # GIVE

        if pending == "give_marks":

            new_marks = pending_value

        # ADD

        elif pending == "add_marks":

            new_marks = (
                old_marks + pending_value
            )

        # REDUCE

        elif pending == "reduce_marks":

            new_marks = (
                old_marks - pending_value
            )

            if new_marks < 0:

                new_marks = 0

        else:

            return "No pending action"

        # SAVE MARKS

        session["question_marks"][
            question_no
        ] = new_marks

        session["current_marks"] = (
            new_marks
        )

        # RECALCULATE TOTAL

        session["total_marks"] = sum(

            session["question_marks"].values()

        )

        # CLEAR PENDING

        session["pending_action"] = None

        session["pending_value"] = 0

        return (

            f"Question {question_no} "

            f"marks are {new_marks}. "

            f"Total marks are "

            f"{session['total_marks']}"

        )

    # --------------------------------
    # NO
    # --------------------------------

    if intent == "no":

        session["pending_action"] = None

        session["pending_value"] = 0

        return "Operation cancelled"

    # --------------------------------
    # NEXT
    # --------------------------------

    if intent == "next":

        session["current_question"] += 1

        current_q = session[
            "current_question"
        ]

        current_marks = session[
            "question_marks"
        ].get(current_q, 0)

        session["current_marks"] = (
            current_marks
        )

        return (

            f"Moved to question "

            f"{current_q}. "

            f"Current marks are "

            f"{current_marks}"

        )

    # --------------------------------
    # PREVIOUS
    # --------------------------------

    if intent == "previous":

        if session["current_question"] > 1:

            session["current_question"] -= 1

        current_q = session[
            "current_question"
        ]

        current_marks = session[
            "question_marks"
        ].get(current_q, 0)

        session["current_marks"] = (
            current_marks
        )

        return (

            f"Moved to question "

            f"{current_q}. "

            f"Current marks are "

            f"{current_marks}"

        )

    # --------------------------------
    # REPEAT
    # --------------------------------

    if intent == "repeat":

        return (

            f"Repeating question "

            f"{session['current_question']}"

        )

    # --------------------------------
    # GIVE MARKS
    # --------------------------------

    if intent == "give_marks":

        if value <= 0:

            return (
                "Marks value not detected. "
                "Please repeat clearly"
            )

        session["pending_action"] = (
            "give_marks"
        )

        session["pending_value"] = value

        return (

            f"You want to give "

            f"{value} marks. "

            f"Say yes or no"

        )

    # --------------------------------
    # ADD MARKS
    # --------------------------------

    if intent == "add_marks":

        if value <= 0:

            return (
                "Marks value not detected. "
                "Please repeat clearly"
            )

        future_marks = (

            session["current_marks"] + value

        )

        if future_marks > 10:

            return (

                "Question marks "

                "cannot exceed 10"

            )

        session["pending_action"] = (
            "add_marks"
        )

        session["pending_value"] = value

        return (

            f"You want to add "

            f"{value} marks. "

            f"Current marks will become "

            f"{future_marks}. "

            f"Say yes or no"

        )

    # --------------------------------
    # REDUCE MARKS
    # --------------------------------

    if intent == "reduce_marks":

        future_marks = (

            session["current_marks"] - value

        )

        if future_marks < 0:

            future_marks = 0

        session["pending_action"] = (
            "reduce_marks"
        )

        session["pending_value"] = value

        return (

            f"You want to reduce "

            f"{value} marks. "

            f"Current marks will become "

            f"{future_marks}. "

            f"Say yes or no"

        )

    # --------------------------------
    # SHOW MARKS
    # --------------------------------

    if intent == "show_marks":

        return (

            f"Current marks are "

            f"{session['current_marks']}"

        )

    # --------------------------------
    # SHOW TOTAL
    # --------------------------------

    if intent == "show_total_marks":

        return (

            f"Total marks are "

            f"{session['total_marks']}"

        )

    # --------------------------------
    # HELP
    # --------------------------------

    if intent == "help":

        return (

            "Available commands are "

            "next", "previous", "repeat",

            "give marks", "add marks",

            "reduce marks", "show marks",

            "show total marks",

            "help", "stop"

        )

    # --------------------------------
    # STOP
    # --------------------------------

    if intent == "stop":

        return "Stopping voice assistant"

    return "Command not recognized"
```

### `backend/voice/local_voice_assistant.py`
```python
import time

from backend.voice.speech_to_text import (
    listen
)

from backend.voice.text_to_speech import (
    speak
)

from backend.voice.intent_engine import (
    detect_intent
)

from backend.voice.action_engine import (
    execute_action
)


def start_assistant():

    speak(

        "Blind Evaluator AI system is ready"

    )

    while True:

        speak(

            "Listening for your command"

        )

        command = listen()

        print(

            f"Teacher said: {command}"

        )

        intent, value = detect_intent(
            command
        )
        print(f"RAW COMMAND: {command}")
        print(f"INTENT: {intent}")
        print(f"VALUE: {value}")
        
        response = execute_action(
            intent,
            value
        )

        print(

            f"System: {response}"

        )

        speak(response)

        time.sleep(0.5)

        if intent == "stop":

            break


if __name__ == "__main__":

    start_assistant()
```

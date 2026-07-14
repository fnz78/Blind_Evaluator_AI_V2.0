# Phase 4 – Voice-Based Question Navigation and Evaluation Workflow

## Overview

Phase 4 transforms the Blind Evaluator from a simple voice-enabled file reader into a complete voice-driven answer paper evaluation system.

In this phase, the blind teacher can:

* Scan answer sheet files
* Open a selected file
* Read student answers
* Navigate between questions
* Jump directly to a specific question
* Assign marks
* Modify marks
* View marks
* View total marks
* Close files
* Request help
* Stop the assistant

All actions are performed using voice commands without requiring a mouse, keyboard, or visual interaction.

---

# Objectives

The primary objectives of Phase 4 are:

1. Enable voice-based answer paper navigation.
2. Allow question-wise evaluation.
3. Support voice-based marks entry.
4. Maintain evaluation state during the session.
5. Provide spoken feedback after every action.
6. Calculate total marks dynamically.
7. Improve accessibility for blind and partially sighted teachers.

---

# Features Implemented

## File Management

### Scan Files

The assistant scans available answer sheets and creates an indexed list of files.

### Open File

The teacher can open a specific file using a voice command.

### Read File

The assistant reads the selected answer sheet and automatically parses questions.

### Close File

The currently opened file can be closed and removed from the active session.

---

## Question Navigation

### Read First Question

After parsing, the assistant automatically reads the first detected question.

### Next Question

Moves to the next question in the answer sheet.

### Previous Question

Returns to the previous question.

### Repeat Question

Repeats the currently active question.

### Go To Question

Directly navigates to a specific question number.

---

## Marks Evaluation

### Give Marks

Assign marks to the current question.

### Add Marks

Increase marks already assigned.

### Reduce Marks

Decrease marks already assigned.

### Confirmation Workflow

All mark modifications require confirmation using:

* Yes
* No

before changes are saved.

---

## Marks Management

### Show Marks

Displays marks assigned to the currently selected question.

### Show Total Marks

Displays:

Current Total Marks

Out Of

Maximum Marks For The Paper

Example:

Total marks are 45 out of 60

---

## Accessibility Features

### Fully Voice Driven

All operations are controlled through speech.

### Spoken Feedback

The assistant verbally confirms every successful action.

### Navigation Assistance

Teachers can move through questions without visual interaction.

### Session Awareness

The assistant remembers:

* Current file
* Current question
* Current marks
* Total marks
* Evaluation progress

during the active session.

---

# Architecture

## Input Layer

Voice Commands

↓

Speech Recognition

↓

Intent Detection

↓

Action Engine

↓

Session State

↓

Text To Speech

---

# Phase 4 Workflow

Teacher Starts Assistant

↓

Scan Files

↓

Open File

↓

Read File

↓

Question Parser Loads Questions

↓

Read Question

↓

Navigate Questions

↓

Assign Marks

↓

Confirm Marks

↓

Update Session

↓

Show Total Marks

↓

Close File

↓

Stop Assistant

---

# Session Data Managed

The system maintains:

* Current file
* Parsed questions
* Current question
* Current question marks
* Total marks
* Maximum marks
* Pending actions
* Pending mark values

This information remains available throughout the evaluation session.

---

# Folder Structure Used

backend/

├── voice/

│   ├── speech_to_text.py

│   ├── text_to_speech.py

│   ├── intent_engine.py

│   ├── fuzzy_matcher.py

│   ├── command_aliases.py

│   ├── action_engine.py

│   ├── session_state.py

│   └── local_voice_assistant.py

│

├── parser/

│   └── question_parser.py

│

├── file_engine/

│   ├── file_discovery.py

│   ├── file_indexer.py

│   └── document_reader.py

---

# Commands Supported

## File Commands

* scan
* scan files
* open one
* open two
* open three
* read
* read file
* close file

## Navigation Commands

* next
* previous
* repeat
* question one
* question two
* question five

## Marks Commands

* give 3 marks
* add 2 marks
* reduce 1 mark
* yes
* no

## Information Commands

* show marks
* total marks
* help

## System Commands

* stop

---

# Testing Completed

The following functionality was tested successfully:

✓ File scanning

✓ File opening

✓ File reading

✓ Question parsing

✓ Next question

✓ Previous question

✓ Repeat question

✓ Go to question

✓ Give marks

✓ Add marks

✓ Reduce marks

✓ Marks confirmation

✓ Show marks

✓ Show total marks

✓ Close file

✓ Help command

✓ Stop command

---

# Current Limitations

1. Marks are stored only in memory.
2. Evaluation data is lost when the application closes.
3. No database storage exists yet.
4. No report generation exists yet.
5. No automatic Excel export exists yet.
6. No cloud synchronization exists yet.
7. Multi-word numbers such as twenty seven require future enhancement.

---

# Outcome

At the completion of Phase 4, the Blind Evaluator is capable of conducting a complete voice-driven answer paper evaluation workflow, including question navigation, mark assignment, mark modification, and total score calculation without requiring any visual interaction.

---

# Code Implementation for Phase 4

### `backend/voice/speech_to_text.py`

```python
import queue
import json

import sounddevice as sd

from vosk import (
    Model,
    KaldiRecognizer
)

# ---------------------------------------------------
# AUDIO QUEUE
# ---------------------------------------------------

audio_queue = queue.Queue()

# ---------------------------------------------------
# LOAD INDIAN ENGLISH MODEL
# ---------------------------------------------------

model = Model(
    "models/vosk-model"
)

# ---------------------------------------------------
# MICROPHONE DEVICE
# ---------------------------------------------------

DEVICE_INDEX = 1

# ---------------------------------------------------
# AUDIO CALLBACK
# ---------------------------------------------------

def callback(indata, frames, time, status):

    if status:

        print(status)

    audio_queue.put(
        bytes(indata)
    )

# ---------------------------------------------------
# MAIN LISTEN FUNCTION
# ---------------------------------------------------

def listen():

    recognizer = KaldiRecognizer(
        model,
        16000
    )

    print("\nListening...\n")

    with sd.RawInputStream(

        samplerate=16000,

        blocksize=8000,

        device=DEVICE_INDEX,

        dtype="int16",

        channels=1,

        callback=callback

    ):

        while True:

            data = audio_queue.get()

            if recognizer.AcceptWaveform(data):

                result = json.loads(

                    recognizer.Result()

                )

                text = result.get(
                    "text",
                    ""
                )

                print(
                    f"You said: {text}"
                )

                if text.strip():

                    return (
                        text
                        .lower()
                        .strip()
                    )
```

### `backend/voice/text_to_speech.py`

```python
import pyttsx3
import time

def speak(text):

    try:

        # CREATE NEW ENGINE EVERY TIME

        engine = pyttsx3.init('sapi5')

        voices = engine.getProperty('voices')

        engine.setProperty(
            'voice',
            voices[1].id
        )

        engine.setProperty(
            'rate',
            120
        )

        engine.setProperty(
            'volume',
            1.0
        )

        print(f"System: {text}")

        engine.say(text)

        engine.runAndWait()

        engine.stop()

        time.sleep(1)

        print("System finished speaking")

    except Exception as e:

        print("TTS ERROR:", e)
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

# ============================================
# NUMBER WORDS
# ============================================

NUMBER_WORDS = {

    "zero": 0,
    "zro": 0,

    "one": 1,
    "won": 1,
    "wan": 1,
    "wn":1,
    "wun":1,
    "wen":1,

    "two": 2,
    "to": 2,
    "too": 2,
    "twwo":2,
    "tww":2,
    "tu":2,
    "tw":2,
  

    "three": 3,
    "tree": 3,
    "free": 3,
    "thri":3,
    "thre":3,
    "threee":3,
    "thriee":3,
    "thr":3,
    "thhree":3,
  

    "four": 4,
    "for": 4,
    "fr": 4,
    "fower":4,
    "fourr":4,
    "fourr":4,


    "five": 5,
    "fiv": 5,
    "faiv": 5,
    "fave": 5,
    "fivv":5,
    "fivv":5,

    "six": 6,
    "siks": 6,
    "si":6,
    "s":6,
    "sixx":6,
    "siks":6,
    "sixxx":6,
    "sixxxx":6,
    "sixxxxxx":6,
    "sixxxxxxx":6,
    "sixxxxxxxx":6,
    "sixxxxxxxxx":6,
    "sixxxxxxxxx":6,

  

    "seven": 7,
    "sev":7,
    "sevin":7,
    "saiven":7,
    "savn":7,
    "saven":7,
    "seve":7,
    "saivn":7,
    "seevn":7,
    "sevn":7,
    "sivn":7,
    "sevyn":7,
    "seevn":7,
    "saivin":7,
    "saven":7,
    "sevun":7,
    "saiven":7,
    "saeven":7,
    "saivun":7,
    "saivon":7,
    "sevan":7,
    "saivun":7,
    "saivon":7,
  

    "eight": 8,
    "ate": 8,
    "eigt":8,
    "aite":8,
    "aight":8,
    "eighty":8,
    "eigh":8,
    "eige": 8,
    "eit": 8,
    "eigt": 8,


    "nine": 9,
    "nein":9,
    "nein":9,

    "ten": 10,
    "tn":10,
    "tne":10,
  
    "eleven":11,
    "twelve":12,
    "thirteen":13,
    "fourteen":14,
    "fifteen":15,

    "sixteen":16,
    "seventeen":17,
    "eighteen":18,
    "nineteen":19,

    "twenty":20
  
  
  
}




# ============================================
# EXTRACT NUMBER
# ============================================

def extract_number(command):

    words=command.split()
  

    # WORD NUMBERS

    for word in words:

        if word in NUMBER_WORDS:

            return NUMBER_WORDS[word]

    match = re.search(r"\d+", command)

    if match:

        return int(match.group())


    return 0


# ============================================
# MAIN INTENT DETECTION
# ============================================

def detect_intent(command):
    # ========================================
    # CLEAN COMMAND
    # ========================================
    command = command.lower().strip()

    print(f"RAW COMMAND: {command}") 

    # ========================================
    # EXTRACT NUMBER
    # ========================================

    value = extract_number(command)

    # ========================================
    # DIRECT SHORT COMMANDS
    # ========================================
    if command.startswith("file"):
        return ("open_file", value)
    if command.startswith("question"):
        return ("go_to_question", value)
    if command.startswith("mark"):
        return ("give_marks", value)
    if command.startswith("add"):
        return ("add_marks", value)
    if command.startswith("minus"):
        return ("reduce_marks", value)
    if command.startswith("scan") and command.endswith("files"):
        return ("scan_files", 0)
    if command.startswith("read") and command.endswith("file"):
        return ("read_file", 0)
    if command.startswith("next"):
        return ("next", 0)
    if command.startswith("repeat"):
        return ("repeat", 0)
    if command.startswith("help"):
        return ("help", 0)
    if command.startswith("stop"):
        return ("stop", 0)
    if command.startswith("yes"):
        return ("yes", 0)
    if command.startswith("no"):
        return ("no", 0)
  
    # ========================================
    # STRICT COMMANDS
    # ========================================
    STRICT_COMMANDS = { 
        "scan": "scan_files", 
        "read": "read_file",
        "open": "open_file",
        "close": "close_file",
        "next": "next", 
        "previous": "previous", 
        "repeat": "repeat", 
        "help": "help", 
        "stop": "stop", 
        "yes": "yes", 
        "no": "no",
        "add": "add_marks",
        "minus": "reduce_marks",
        "show": "show_marks", 
        "total": "show_total_marks",
        "mark": "give_marks",
        "question": "go_to_question",
        "file": "open_file",
        "next": "next",
        "previous": "previous",
        "repeat": "repeat",
        "help": "help",
        "stop": "stop",
        "yes": "yes",
        "no": "no",
        "plus": "add_marks",
        "minus": "reduce_marks",
        "show": "show_marks",
        "total": "show_total_marks",
        "mark": "give_marks",
        "question": "go_to_question",
        "file": "open_file",
        "next": "next",
        "previous": "previous",
        "repeat": "repeat",
        "help": "help",
        "stop": "stop",
        "yes": "yes",
        "no": "no",
        "plus": "add_marks",
        "minus": "reduce_marks",
        "show": "show_marks",
        "total": "show_total_marks",
        "mark": "give_marks",
        "question": "go_to_question",
        "file": "open_file",
        "next": "next",
        "previous": "previous",
        "repeat": "repeat",
        "help": "help",
        "stop": "stop",
        "yes": "yes",
        "no": "no",
        "plus": "add_marks",
        "minus": "reduce_marks",
        "show": "show_marks",
        "total": "show_total_marks"
    }
    if command in STRICT_COMMANDS:
        return (STRICT_COMMANDS[command], value)

    # ========================================
    # FUZZY DETECTION
    # ========================================
    detected_command, score = search_commands( command, COMMAND_ALIASES )
  
    print(f"Detected: {detected_command}")
    print(f"Score: {score}")

    if score >= 75:
        return (detected_command, value)
      
    return ("unknown", 0)

    # ========================================
    # GO TO QUESTION
    # ========================================
    if "question" in command: 
        return ("go_to_question", value)
  
    # ========================================
    # GIVE MARKS
    # ========================================
    if ( "mark" in command and ( "give" in command or "set" in command or command.startswith("mark") ) ): 

        return ("give_marks", value)
  
    # ========================================
    # ADD MARKS
    # ========================================
    if ( "add" in command or "increase" in command or "plus" in command ):

        return ("add_marks", value)
  
    # ========================================
    # REDUCE MARKS
    # ========================================
    if ( "reduce" in command or "minus" in command or "decrease" in command or "subtract" in command ):
 
        return ("reduce_marks", value)
  
  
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

### `backend/voice/command_aliases.py`

```python
# SIMPLIFIED ACCESSIBILITY COMMANDS
# ============================================

COMMAND_ALIASES = {

    # --------------------------------
    # NAVIGATION
    # --------------------------------

    "next": [
        "next",
        "nex",
        "neck",
        "next question",
        "move next",
        "nexx",
        "nexxt"
    ],

    "previous": [
        "previous",
        "prev",
        "preev",
        "prevew",
        "privew",
        "privews",
        "prevews",
         "rare v s",
         "prayer v s"
        "previews",
      
    ],

    "repeat": [
        "repeat",
        "rip it",
        "riped",
        "rip it's",
        "rip eets",
        "rip eet",
        "rabi s",
        "repeat question"
    ],
  
    # -----------------------------
    # GO TO QUESTION
    # -----------------------------

    "go_to_question": [
        "question","q","questin","question two","question one","question three","question four",
        "question five","question six","question seven","question eight","question nine","question ten",
        "question eleven","question twelve","question thirteen","question fourteen","question fifteen","question sixteen",
        "question seventeen","question eighteen","question nineteen","question twenty","question twenty one",
        "queston","qest","ques","quset","qestn","qes",
        "qestion","qoestion","qestun",
        "qoestn","qoestin","qoeston","qoestion","qoestoin",
        "go to question",
        "q1","q2","q3","q4","q5","q6","q7","q8","q9","q10",
        "q11","q12","q13","q14","q15","q16","q17","q18","q19","q20"
    ],
  
    # --------------------------------
    # GIVE MARKS
    # --------------------------------

    "give_marks": [
        "give marks",
        "marks", 
        "mark","marrk","marrks","markss",
        "give mark","give two marks", "give three marks",
        "give four marks","give five marks",
        "give six marks","give seven marks",
        "give eight marks","give nine marks",
        "give ten marks",
        "one mark","two marks", "three marks",
        "four marks","five marks",
        "six marks","seven marks",
        "eight marks","nine marks",
        "ten marks",
    ],

    # --------------------------------
    # ADD MARKS
    # --------------------------------

    "add_marks": [
        "add","plus","add marks","add one mark"
        "add two marks","add three marks",
        "add four marks","add five marks",
        "add six marks","add seven marks",
        "add eight marks","add nine marks",
        "add ten marks",
        "plus two marks","plus three marks",
        "plus four marks","plus five marks",
        "plus six marks","plus seven marks",
        "plus eight marks","plus nine marks",
        "plus ten marks"
    ],

    # --------------------------------
    # REDUCE MARKS
    # --------------------------------

    "reduce_marks": [
        "reduce","minus","less","reduce marks","minus one mark"
        "minus two marks","minus three marks",
        "minus four marks","minus five marks",
        "minus six marks","minus seven marks",
        "minus eight marks","minus nine marks",
        "minus ten marks",
        "less two marks","less three marks",
        "less four marks","less five marks",
        "less six marks","less seven marks",
        "less eight marks","less nine marks",
        "less ten marks",
      
      
    ],

    # --------------------------------
    # SHOW MARKS
    # --------------------------------

    "show_marks": [
        "show marks",
        "show",
        "current marks"
    ],

    # --------------------------------
    # SHOW TOTAL MARKS
    # --------------------------------

    "show_total_marks": [
        "show total marks","total"
        "total marks","totl","totall","totalss","totall marks"
    ],


    # --------------------------------
    # FILE COMMANDS
    # --------------------------------

    "scan_files": [
        "scan","scann", "scan files"

    ],

    "open_latest_file": [
        "latest","recent","newest","last"
        "latest file",
        "recent file"

    ],

    "open_file": [
        "open",
        "open file",
        "open one",
        "open two",
        "open three",
        "open four",
        "open five",
        "open six",
        "open seven",
        "open eight",
        "open nine",
        "open ten",
        "open eleven",
        "open twelve",
        "open thirteen",
        "open fourteen",
        "open fifteen",
        "open sixteen",
        "open seventeen",
        "open eighteen",
        "open nineteen",
        "open twenty",
    ],

    "read_file": [
        "read","reed","read paper","read document"

    ],

    "close_file": [
        "close",
        "close file",
        "close","crose","class","carlos","floor","floors","closen","yours"

    ],

    # --------------------------------
    # CONFIRMATION
    # --------------------------------

    "yes": [
        "yes"
    ],

    "no": [
        "no"
    ],

    # --------------------------------
    # SYSTEM
    # --------------------------------

    "help": [
        "help",
        "assist",
        "commands",
        "help",
        "hel",
        "hey",
        "he"
    ],

    "stop": [
        "stop",
        "stock",
        "stop it",
        "top"
    ]
}
```

### `backend/voice/action_engine.py`

```python
from backend.voice.session_state import (
    session
)
from backend.file_engine.file_discovery import (

    scan_files,
    get_latest_file

)

from backend.file_engine.document_reader import (

    read_document

)

from backend.file_engine.file_indexer import (
    build_file_index
)
from backend.parser.question_parser import (
    parse_questions
)

def execute_action(intent, value):

    # --------------------------------
    # YES
    # --------------------------------

    if intent == "yes":

        parsed_questions = session.get( 
            "parsed_questions",
            [] 
        )

        if not parsed_questions: 
          
            return "No questions loaded"
      
        current_index=(session["current_question"]-1
        )

        question_data = parsed_questions[current_index]

        question_no = question_data[ "question_no" ]

        pending = session["pending_action"]

        pending_value = session["pending_value"]

        old_marks = session[
            "question_marks"
        ].get(question_no, 0)

        # GIVE MARKS

        if pending == "give_marks":

            new_marks = pending_value

        # ADD MARKS

        elif pending == "add_marks":

            new_marks = (
                old_marks + pending_value
            )

        # REDUCE MARKS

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

            f"Question {question_no}."

            f"marks recorded as "

            f"{new_marks}."

            f"Total marks are "

            f"{session['total_marks']}."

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

        questions = session.get(
            "parsed_questions",
            []
        )

        # --------------------------------
        # NO QUESTIONS LOADED
        # --------------------------------

        if not questions:

            return "No questions loaded"

        # --------------------------------
        # LAST QUESTION CHECK
        # --------------------------------

        if session["current_question"] >= len(
            questions
        ):

            return (
                "You are already at "
                "the last "
                "question"
            )

        # --------------------------------
        # MOVE NEXT
        # --------------------------------

        session["current_question"] += 1

        current_q = session[
            "current_question"
        ]

        if current_q <= 0:
          
            return "Invalid question number"

        current_question_data = questions[
            current_q-1
        ]

        question_text=current_question_data[
            "content"
        ]

        question_no=current_question_data[
            "question_no"
        ]

        section=current_question_data[
            "section"
        ]


        current_marks = session[
            "question_marks"
        ].get(question_no, 0)

        session["current_marks"] = (
            current_marks
        )


        return (

            f"Section {section}. "

            f"Question {question_no}. "

            f"{question_text}. "

            f"Current marks are "

            f"{current_marks}"

        )

    # --------------------------------
    # PREVIOUS
    # --------------------------------

    if intent == "previous":

        questions = session.get(
            "parsed_questions",
            []
        )

        # --------------------------------
        # NO QUESTIONS
        # --------------------------------

        if not questions:

            return "No questions loaded"

        # --------------------------------
        # FIRST QUESTION CHECK
        # --------------------------------

        if session["current_question"] <= 1:

            return (
                "You are already at "
                "the first "
                "question"
            )

        # --------------------------------
        # MOVE BACK
        # --------------------------------

        session["current_question"] -= 1

        current_q = session[
            "current_question"
        ]

        if current_q <= 0:
          
            return "Invalid question number"

        current_question_data = questions[
            current_q-1
        ]

        question_text=current_question_data[
            "content"
        ]

        question_no=current_question_data[
            "question_no"
        ]

        section=current_question_data[
            "section"
        ]

        # --------------------------------
        # LOAD MARKS
        # --------------------------------

        current_marks = session[
            "question_marks"
        ].get(question_no, 0)

        session["current_marks"] = (
            current_marks
        )

        return (

            f"Section {section}. "

            f"Question {question_no}. "

            f"{question_text}. "

            f"Current marks are "

            f"{current_marks}"

        )


    # --------------------------------
    # REPEAT
    # --------------------------------

    if intent == "repeat":

        questions = session.get(
            "parsed_questions", 
            []
        )

        if not questions:

            return "No questions loaded"

        current_q = session[
            "current_question"
        ]

        current_question_data = questions[
            current_q-1
        ]

        question_text=current_question_data[
            "content"
        ]

        question_no=current_question_data[
            "question_no"
        ]

        section=current_question_data[
            "section"
        ]

        current_marks = session[
            "question_marks"
        ].get(question_no, 0)


        return (

            f"Repeating."

            f"Section{section}. "

            f"Question {question_no}. "

            f"{question_text}. "

            f"Current marks are "

            f"{current_marks}"

        )
      
    # --------------------------------
    # GO TO QUESTION
    # --------------------------------

    if intent == "go_to_question":

        questions = session.get(
            "parsed_questions",
            []
        )

        if not questions:

            return "No questions loaded"

        target = value

        if target <= 0:

            return "Invalid question number"

        if target > len(questions):

            return "Question does not exist"

        session["current_question"] = target

        current = questions[
            target - 1
        ]
          
        section = current["section"]

        question_no = current["question_no"]

        question_text = current["content"]

        current_marks = session[
            "question_marks"
            ].get(question_no, 0)

        session["current_marks"] = (
            current_marks
        )

        return (

            f"Moved to section{section}."

            f"Question{question_no}."

            f"{question_text}."

            f"Current marks: {current_marks}"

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

        if value <= 0:

            return (
                "Marks value not detected. "
                "Please repeat clearly"
            )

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
    # SHOW TOTAL MARKS
    # --------------------------------

    if intent == "show_total_marks":

        return (

            f"Total marks are "

            f"{session['total_marks']} "

            f"out of "

            f"{session['maximum_marks']}"

        )

    # --------------------------------
    # SCAN FILES
    # --------------------------------

    if intent == "scan_files":

        indexed_files = build_file_index()

        session["available_files"] = (
            indexed_files
        )

        if not indexed_files:

            return ( 
                "No supported files found"

            )

        response = ""

        total = len(indexed_files)

        response += (
            f"{total} files found. "

        )

        for number, file_data in (indexed_files.items()):

            response += (

                f"File {number}. "
                f"{file_data['name']}. "

            )

        return response
      
    # --------------------------------
    # OPEN LATEST FILE
    # --------------------------------

    if intent == "open_latest_file":

        latest = get_latest_file()

        if latest is None:

            return "No files found"

        session["current_file"] = latest

        return (
          
            "Latest file opened successfully"

        )
  
    # --------------------------------
    # OPEN FILE
    # --------------------------------

    if intent == "open_file":

        indexed_files = session.get(
            "available_files", 
            {}
        )

        if not indexed_files:

            return (

                "Please scan files first"

            )

        if value == 0:

            return (

                "Please say file number"

            )

        if value not in indexed_files:

            return "Invalid file number"

        selected = indexed_files[value]

        session["current_file"] = (

            selected["path"]

        )
        session["current_file_name"] = (
          
            selected["name"]

        )

        return (

            f"Opened file "
            f"{value}."
            f"{selected['name']}"

        )

    # --------------------------------
    # READ FILE
    # --------------------------------

    if intent == "read_file":

        current_file = session.get(
            "current_file"
        )

        if current_file is None:

            return (

                "No file is currently opened"

            )

        text = read_document(current_file)

        if text is None:

            return (
                "Unsupported file format"
            )

        session["document_text"] = text

        # --------------------------------
        # PARSE QUESTIONS
        # --------------------------------


        parsed = parse_questions(text)

        session["parsed_questions"] = (
            parsed
        )

        session["current_question"] = 1

        # # --------------------------------
        # MAXIMUM MARKS FOR THIS PAPER
        # --------------------------------

        session["maximum_marks"] = 60

        # --------------------------------
        # EMPTY CHECK
        # --------------------------------

        session["question_marks"] ={}

        session["current_marks"] = 0

        session["total_marks"] = 0
  
      
        if len(parsed) == 0:

            return (
                "No questions detected"
            )

        first = parsed[0]

        # --------------------------------
        # READ FIRST QUESTION
        # --------------------------------

        return (

            f"Reading  first question."

            f"Section {first['section']}. "

            f"Question {first['question_no']}. "

            f"{first['content']}. "

        )
      
    # --------------------------------
    # CLOSE FILE
    # --------------------------------

    if intent == "close_file":

        session["current_file"] = None

        session["document_text"] = ""

        session["parsed_questions"] = []

        session["current_question"] = 1

        session["question_marks"] ={}

        session["current_marks"] = 0

        session["total_marks"] = 0

        return "File closed successfully"
      
    # --------------------------------
    # HELP
    # --------------------------------

    if intent == "help":

        return (

            "Available commands are "

            "next" , "previous", "repeat",

            "go to question",

            "give marks", "add marks",

            "reduce marks", "show marks",

            "show total marks", "scan files", 

            "open latest file", "open file", "read file", 

            "close file", "help", "stop"

        )

    # --------------------------------
    # STOP
    # --------------------------------

    if intent == "stop":

        return "Stopping voice assistant"

    # --------------------------------
    # UNKNOWN
    # --------------------------------

    return "Command not recognized"
```

### `backend/voice/session_state.py`

```python
session = {

    "current_file": None,

    "document_text": "",

    "parsed_questions": [],

    "current_question": 1,

    "current_marks": 0,

    "total_marks": 0,
  
    "maximum_marks": 0,
  
    "question_marks": {},

    "pending_action": None,

    "pending_value": 0,

    "available_files": {},

    "evaluation_finished": False

}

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

### `backend/parser/question_parser.py`

```python
import re


def parse_questions(text):

    parsed_questions = []

    # --------------------------------
    # CLEAN TEXT
    # --------------------------------

    text = text.replace("=", " ")

    text = re.sub(r"\n+", "\n", text)

    # --------------------------------
    # QUESTION PATTERN
    # --------------------------------

    pattern = re.compile(

        r"(Question\s+([A-Z]?\d+)\s*:)(.*?)(?=Question\s+[A-Z]?\d+\s*:|End of Answer Sheet|$)",

        re.DOTALL | re.IGNORECASE

    )

    matches = pattern.findall(text)

    # --------------------------------
    # PARSE QUESTIONS
    # --------------------------------

    for index, match in enumerate(matches):

        full_question = match[0]

        question_no = match[1]

        content = match[2].strip()

        # --------------------------------
        # DETECT SECTION
        # --------------------------------

        section = None

        if question_no.startswith("A"):

            section = "A"

        elif question_no.startswith("B"):

            section = "B"

        elif question_no.startswith("C"):

            section = "C"

        parsed_questions.append({

            "index": index + 1,

            "question_no": question_no,

            "section": section,

            "content": content

        })

    return parsed_questions
```

### `backend/file_engine/file_discovery.py`

```python
from pathlib import Path


SUPPORTED_FILES = [

    ".txt",
    ".pdf",
    ".docx"

]

BASE_FOLDER = "data/answer_sheets"


def scan_files():

    files = []

    folder = Path(BASE_FOLDER)

    if not folder.exists():

        return []

    for file in folder.iterdir():

        if file.suffix.lower() in SUPPORTED_FILES:

            files.append(str(file))

    return files


def get_latest_file():

    files = scan_files()

    if not files:

        return None

    latest = max(

        files,

        key=lambda x: Path(x).stat().st_mtime

    )

    return latest
```

### `backend/file_engine/file_indexer.py`

```python
from pathlib import Path

from backend.file_engine.file_discovery import (
    scan_files
)


def build_file_index():

    files = scan_files()

    indexed_files = {}

    counter = 1

    for file_path in files:

        file_name = Path(file_path).stem

        friendly_name = (

            file_name
            .replace("_", " ")
            .replace("-", " ")
        )

        indexed_files[counter] = {

            "name": friendly_name,
            "path": file_path
        }

        counter += 1

    return indexed_files
```

### `backend/file_engine/document_reader.py`

```python
from pathlib import Path

import fitz

from docx import Document

from backend.file_engine.text_cleaner import (
    clean_text
)


def read_txt(file_path):

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:

        text = file.read()

    return clean_text(text)


def read_docx(file_path):

    doc = Document(file_path)

    full_text = []

    for para in doc.paragraphs:

        full_text.append(para.text)

    return clean_text(
        "\n".join(full_text)
    )


def read_pdf(file_path):

    doc = fitz.open(file_path)

    text = ""

    for page in doc:

        text += page.get_text()

    return clean_text(text)


def read_document(file_path):

    suffix = Path(file_path).suffix.lower()

    if suffix == ".txt":

        return read_txt(file_path)

    elif suffix == ".docx":

        return read_docx(file_path)

    elif suffix == ".pdf":

        return read_pdf(file_path)

    else:

        return None
```

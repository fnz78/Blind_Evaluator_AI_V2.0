# Blind Evaluator AI — Phase 2.5

# Intelligent Voice Understanding Layer

---

# PURPOSE

Phase 2.5 upgrades the assistant from exact command matching to intelligent voice understanding.

The assistant now supports:

- fuzzy command recognition
- accent tolerance
- misheard speech recovery
- command aliases
- intent detection

---

# FEATURES

✅ Fuzzy matching using RapidFuzz  
✅ Indian accent tolerance  
✅ Alias-based command detection  
✅ Intent recognition  
✅ Misheard word recovery  
✅ Continuous voice interaction  

---

# ARCHITECTURE

Teacher Speech
↓
Vosk Recognition
↓
Raw Text
↓
Intent Engine
↓
Fuzzy Matcher
↓
Best Command Detection
↓
Action Execution
↓
Voice Feedback

---

# NEW FILES

`	ext
backend/voice/

├── command_aliases.py
├── fuzzy_matcher.py
├── intent_engine.py
`
REQUIREMENTS
pip install rapidfuzz
COMMAND ALIAS SYSTEM

Example:

nex → next
neck → next
previews → previous
stop it → stop
FUZZY MATCHING

Uses:

rapidfuzz.fuzz.ratio()

to compare spoken commands with known aliases.

DETECTION FLOW

Voice Input
↓
Convert to lowercase
↓
Search aliases
↓
Calculate similarity score
↓
Choose best intent
↓
Execute action

TESTING

Run:

python -m backend.voice.local_voice_assistant
TEST COMMANDS

Say naturally:

next question
stop it
go back
repeat question
EXPECTED OUTPUT
Moved to question 2
Stopping assistant
Moved to question 1
Repeating question 1
CURRENT VERIFIED COMMANDS

✅ next
✅ previous
✅ repeat
✅ help
✅ stop

PHASE 2.5 STATUS

✅ Intelligent voice detection completed
✅ Fuzzy hearing completed
✅ Accent tolerance completed
✅ Alias detection completed
✅ Intent engine completed


---

# IMPORTANT

Do NOT start Phase 3 yet.

Next build ONLY:

# Phase 2.6

which adds:

- marks parser
- give marks
- add marks
- reduce marks
- yes/no confirmation
- session state
- total marks logic

That is your next stable layer.

---

# CODE FILES

### backend/voice/command_aliases.py
`python
COMMAND_ALIASES = {

    # --------------------------------
    # NAVIGATION
    # --------------------------------

    "next": [
        "next",
        "nex",
        "neck",
        "next question"
    ],

    "previous": [
        "previous",
        "go back",
        "back",
        "previews"
    ],

    "repeat": [
        "repeat",
        "say again",
        "repeat question"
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
`

### backend/voice/fuzzy_matcher.py
`python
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
`

### backend/voice/intent_engine.py
`python
from backend.voice.command_aliases import (
    COMMAND_ALIASES
)

from backend.voice.fuzzy_matcher import (
    search_commands
)


def detect_intent(command):

    command = command.lower().strip()

    best_match, score = search_commands(

        command,
        COMMAND_ALIASES

    )

    print(
        f"Detected: {best_match}"
    )

    print(
        f"Score: {score}"
    )

    if score >= 60:

        return best_match

    return "unknown"
`

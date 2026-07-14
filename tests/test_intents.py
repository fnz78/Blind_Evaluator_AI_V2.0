# tests/test_intents.py
import sys
import os

# ============================================
# FIX: Add project root to Python path
# ============================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

# Now you can import from backend
from backend.voice.intent_engine import detect_intent
from backend.voice.session_state import session

tests = [

    "give five",
    "give ten",

    "add two",
    "add six",

    "minus one",
    "minus four",

    "question five",
    "question sixteen",

    "file one",
    "file four",

    "show marks",
    "total marks"
]

for t in tests:

    intent, value = detect_intent(t)

    print(
        t,
        "->",
        intent,
        value
    )
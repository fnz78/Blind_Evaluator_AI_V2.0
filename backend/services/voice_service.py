# backend/services/voice_service.py
import time
from backend.voice.speech_to_text import listen
from backend.voice.command_normalizer import normalize_command
from backend.voice.intent_engine import detect_intent, extract_number
from backend.voice.action_engine import execute_action
from backend.voice.session_state import session
from backend.evaluation.pending_action_handler import clear_pending_action

def process_command(command: str = None) -> str:
    """
    Core backend command processor.
    If command is None, activates microphone audio listening.
    Otherwise, processes the input text command string.
    """
    if command is None:
        command = listen()
        if not command:
            return "No command captured from microphone."

    print("=" * 50)
    print("RAW COMMAND RECEIVED:", command)
    print("=" * 50)

    # Normalize command
    normalized = normalize_command(command)
    print(f"Normalized Command: '{normalized}'")

    # Handle pending number states (e.g. following a "go to question" or "give marks")
    if session.get("awaiting_number"):
        if normalized == "stop":
            clear_pending_action()
            return "Pending operation cancelled."
        
        value = extract_number(normalized)
        print(f"Extracted Pending Value: {value}")
        
        if value == 0:
            return "Please repeat the number."
            
        intent = session["pending_action"]
        clear_pending_action()
    else:
        intent, value = detect_intent(normalized)

    print(f"Detected Intent: {intent}, Value: {value}")

    # Dispatch to business logic action engine
    response = execute_action(intent, value)
    return response

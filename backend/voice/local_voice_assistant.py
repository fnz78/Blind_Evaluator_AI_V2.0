import time

from backend.voice.speech_to_text import listen
from backend.voice.text_to_speech import speak
from backend.voice.session_state import session
from backend.evaluation.pending_action_handler import clear_pending_action
from backend.voice.intent_engine import detect_intent, extract_number
from backend.voice.action_engine import execute_action
from backend.voice.command_normalizer import normalize_command


def start_assistant():
    
    # ============================================
    # FIX: Auto-welcome on first launch
    # ============================================
    
    if not session.get("welcome_shown"):
        session["welcome_shown"] = True
        speak(
            "Welcome to Blind Evaluator AI. "
            "This is a voice-controlled evaluation system. "
            "To find answer sheets, say scan files. "
            "To open a file, say open file 1. "
            "To read a file, say read file. "
            "To go to next question, say next. "
            "To go to previous question, say previous. "
            "To give marks, say give 3 marks. "
            "To go to question number, say go to question 5. "
            "To finish, say finish evaluation. "
            "For all commands, say help. "
            "To exit, say stop"
        )
        time.sleep(1)
    
    speak("Blind Evaluator AI system is ready")

    while True:
        speak("Listening for your command")
        print(f"AWAITING NUMBER: {session['awaiting_number']}")
        print(f"PENDING ACTION: {session['pending_action']}")
        
        command = listen()
        print("=" * 50)
        print("RAW COMMAND OUTPUT:", command)
        print("=" * 50)
        
        print("BEFORE NORMALIZE:", command)
        command = normalize_command(command)
        print("AFTER NORMALIZE:", command)
        
        print(f"Teacher said: {command}")
        
        # PENDING NUMBER MODE
        if session["awaiting_number"]:
            if command == "stop":
                clear_pending_action()
                break
            
            value = extract_number(command)
            print(f"PENDING VALUE: {value}")
            
            if value == 0:
                speak("Please repeat the number")
                time.sleep(1)
                continue
            
            intent = session["pending_action"]
            clear_pending_action()
        else:
            intent, value = detect_intent(command)
        
        print(f"RAW COMMAND: {command}")
        print(f"INTENT: {intent}")
        print(f"VALUE: {value}")
        
        response = execute_action(intent, value)
        print(f"System: {response}")
        speak(response)
        time.sleep(1.5)
        
        if intent == "stop":
            break


if __name__ == "__main__":
    start_assistant()
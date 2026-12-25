import re

from backend.voice.command_aliases import (
    COMMAND_ALIASES
)

from backend.voice.fuzzy_matcher import (
    search_commands
)
from backend.voice.session_state import session
from backend.evaluation.pending_action_handler import start_pending_action, clear_pending_action 
# ============================================
# NUMBER WORDS
# ============================================


NUMBER_WORDS = {
    "zero": 0, "zro": 0,
    "one": 1, "won": 1, "wan": 1, "on": 1,
    "two": 2, "too": 2, "to": 2, "tw": 2, "tu": 2,
    "three": 3, "tree": 3, "thr": 3, "th": 3,
    "four": 4, "for": 4, "fore": 4, "fo": 4,
    "five": 5, "fiv": 5, "faiv": 5, "fife": 5, "fi": 5,
    "six": 6, "siks": 6, "sicks": 6, "si": 6,
    "seven": 7, "sevin": 7, "saiven": 7, "savn": 7, "saven": 7, "sev": 7,
    "eight": 8, "ate": 8, "eigt": 8, "aite": 8, "aight": 8, "eig": 8, "ei": 8,
    "nine": 9, "nein": 9, "niner": 9, "nin": 9, "nine": 9,
    "ten": 10, "tn": 10, "te": 10,
    "eleven": 11, "elevenn": 11, "ele": 11,
    "twelve": 12, "twelv": 12, "twe": 12,
    "thirteen": 13, "thirteene": 13, "thir": 13,
    "fourteen": 14, "foutten": 14, "fourte": 14,
    "fifteen": 15, "fifteene": 15, "fift": 15,
    "sixteen": 16, "sixteene": 16, "sixte": 16,
    "seventeen": 17, "seventene": 17, "sevent": 17,
    "eighteen": 18, "eightene": 18, "eighte": 18,
    "nineteen": 19, "ninetne": 19, "ninet": 19,
    "twenty": 20, "twennty": 20, "twent": 20,
}

# ============================================
# EXTRACT NUMBER - FIXED
# ============================================

def extract_number(command):
    """Extract number from voice command text"""
    import re
    # ============================================
    # FIX: Clean command
    # ============================================
    command = re.sub(r'[^\w\s]', '', command)  # Remove punctuation
    command = re.sub(r'\s+', ' ', command)      # Remove extra spaces
    command = command.strip().lower()
    
    print(f"CLEANED COMMAND: {command}")
    # ============================================
    # FIX 1: Remove "file" and "files" from command
    # ============================================
    command = command.replace("file", "").replace("files", "")
    command = command.strip()
    
    # ============================================
    # FIX 2: Try regex for digits first
    # ============================================
    match = re.search(r'([A-Za-z]?)(\d+)', command)
    if match:
        return int(match.group(2))
    
    # ============================================
    # FIX 3: Check NUMBER_WORDS first (exact matches)
    # ============================================
    words = command.lower().split()
    
    for word in words:
        if word in NUMBER_WORDS:
            print(f"  → Found in NUMBER_WORDS: '{word}' = {NUMBER_WORDS[word]}")
            return NUMBER_WORDS[word]
    
    # Skip these words (they're not numbers)
    skip_words = [
        "open", "question", "give", "add", "reduce", "marks", "mark",
        "answer", "status", "summary", "scan", "read", "close", "show",
        "total", "where", "am", "i", "current", "help", "more", "stop",
        "yes", "no", "finish", "result", "grade", "attended", "check",
        "revaluate", "history","come", "on","oh", "ah", "um", "uh", "ok", "okay", 
        "yeah", "yep", "ya", "sure", "alright","so", "like", "well", "hmm", "ohk", "hmm"
        "hello", "hi", "hey","thanks", "thank", "please","right", "left", "up", "down","go", "move", "jump","wait", "hold", "pause","let", "us", "try"   
    ]
    
    for word in words:
        # Skip command words
        if word in skip_words:
            print(f"  → Skipping word: '{word}'")
            continue
            
        print(f"  Checking word: '{word}'")
        
        # ============================================
        # SINGLE DIGITS (Use EXACT matching)
        # ============================================
        if word == "one" or word == "on":
            print("  → Returning 1")
            return 1
        if word == "two" or word == "tw" or word == "to":
            print("  → Returning 2")
            return 2
        if word == "three" or word == "thr":
            print("  → Returning 3")
            return 3
        if word == "four" or word == "for":
            print("  → Returning 4")
            return 4
        if word == "five" or word == "fiv":
            print("  → Returning 5")
            return 5
        if word == "six" or word == "si":
            print("  → Returning 6")
            return 6
        if word == "seven" or word == "sev":
            print("  → Returning 7")
            return 7
        if word == "eight" or word == "eig":
            print("  → Returning 8")
            return 8
        if word == "nine" or word == "nin":
            print("  → Returning 9")
            return 9
        if word == "ten" or word == "te":
            print("  → Returning 10")
            return 10
        
        # Teens
        if word.startswith("eleven"):
            return 11
        if word.startswith("twelve"):
            return 12
        if word.startswith("thirteen"):
            return 13
        if word.startswith("fourteen"):
            return 14
        if word.startswith("fifteen"):
            return 15
        if word.startswith("sixteen"):
            return 16
        if word.startswith("seventeen"):
            return 17
        if word.startswith("eighteen"):
            return 18
        if word.startswith("nineteen"):
            return 19
        if word.startswith("twenty"):
            return 20
        
    # ============================================
    # FIX 4: Fallback - Check if any word is a digit
    # ============================================
    for word in words:
        if word.isdigit():
            print(f"  → Found digit: '{word}'")
            return int(word)
    
    return 0

# ============================================
# MAIN INTENT DETECTION
# ============================================

def detect_intent(command):
    
    # ============================================
    # FIX: Handle pending number mode
    # ============================================
    
    from backend.voice.session_state import session
    
    # ========================================
    # CLEAN COMMAND
    # ========================================
    
    command = command.lower().strip()
    print(f"RAW COMMAND: {command}")
    
    if session.get("awaiting_number"):
        value = extract_number(command)
        pending_action = session.get("pending_action", "unknown")
        session["awaiting_number"] = False
        print(f"PENDING VALUE: {value}")
        return (pending_action, value)
    
    # ========================================
    # EXTRACT NUMBER
    # ========================================

    value = extract_number(command)
    print(f"EXTRACTED VALUE: {value}")

    # ============================================
    # FIX 10: If command is just a number word
    # ============================================
    
    number_words = ["zero", "one", "two", "three", "four", "five", 
                    "six", "seven", "eight", "nine", "ten",
                    "eleven", "twelve", "thirteen", "fourteen", "fifteen"]
    
    if command in number_words or command.isdigit():
        pending_action = session.get("pending_action")
        if pending_action:
            value = extract_number(command)
            return (pending_action, value)
        else:
            return ("unknown", 0)
   
    
    # ========================================
    # DIRECT SHORT COMMANDS
    # ========================================
    # In detect_intent function, find "open" detection
    # OPEN - with value check
    if command.startswith("open"):
        if value == 0:
            start_pending_action("open_file")
            session["awaiting_number"] = True
            return ("open_file", 0)
        elif value > 10:
            return ("error", 0, "File number must be between 1 and 10")
        else:
            return ("open_file", value)
            
    # QUESTION - with value check
    elif command.startswith("question") or "go to question" in command:
        if value == 0:
            start_pending_action("go_to_question")
            session["awaiting_number"] = True
            return ("go_to_question", 0)
        return ("go_to_question", value)
        
    # GIVE - with value check
    elif command.startswith("give"):
        if value == 0:
            start_pending_action("give_marks")
            session["awaiting_number"] = True
            return ("give_marks", 0)
        return ("give_marks", value)
        
    # ADD - with value check
    elif command.startswith(("add", "plus")):
        if value == 0:
            start_pending_action("add_marks")
            session["awaiting_number"] = True
            return ("add_marks", 0)
        return ("add_marks", value)

    # REDUCE - with value check
    elif command.startswith(("reduce", "minus")):
        if value == 0:
            start_pending_action("reduce_marks")
            session["awaiting_number"] = True
            return ("reduce_marks", 0)
        return ("reduce_marks", value)
        
    # WHERE AM I - No value needed
    elif "where am i" in command or "location" in command:
        return ("where_am_i", 0)
    
    # CURRENT MARKS - No value needed
    elif "current marks" in command:
        return ("show_marks", 0)
    
    # CURRENT QUESTION - No value needed
    elif "current" in command:
        return ("current_question", 0)
        
    # STATUS - No value needed
    elif "status" in command:
        return ("evaluation_status", 0)

    # SUMMARY - No value needed
    elif command.startswith(("summary", "report")):
        return ("summary", 0)

    # SCAN FILES - No value needed
    elif command.startswith("scan") and "files" in command:
        return ("scan_files", 0)
    
    # READ FILE - No value needed
    elif command.startswith("read") and "file" in command:
        return ("read_file", 0)
    
    # SHOW MARKS - No value needed
    elif command in ["show", "marks"]:
        return ("show_marks", 0)
    
    # SHOW TOTAL MARKS - No value needed
    elif command == "total" or "total marks" in command:
        return ("show_total_marks", 0)
    elif command.startswith("answer") or "read answer" in command:
        return ("read_answer", 0)

    # Phase 8 direct commands
    if command.startswith("finish"):
        return ("finish_evaluation", 0)
    if command.startswith("result") or command.startswith("grade"):
        return ("show_result", 0)

    # Navigation
    if command.startswith("next"):
        return ("next", 0)
    if command.startswith("repeat") or command == "again":
        return ("repeat", 0)
    if command.startswith("previous") or command == "prev":
        return ("previous", 0)

    # System
    if command.startswith("help"):
        return ("help", 0)
    if command.startswith("more") or command.startswith("continue"):
        return ("more_commands", 0)
    if command.startswith("stop"):
        return ("stop", 0)
    if command.startswith("yes"):
        return ("yes", 0)
    if command.startswith("no"):
        return ("no", 0)

    # Close File
    if command.startswith("close") or command.startswith("exit"):
        return ("close_file", 0)

    # Phase 9 direct commands
    if "attended" in command and "question" in command:
        return ("attended_questions", 0)
    if "load answer key" in command or "answer key" in command:
        return ("load_answer_key", 0)
    if "check" in command and "answer" in command:
        return ("check_answer", 0)

    # Phase 10 direct commands
    if command.startswith("revaluate") or command.startswith("re-evaluate"):
        if value == 0:
            start_pending_action("revaluate")
            session["awaiting_number"] = True
            return ("revaluate", 0)
        return ("revaluate", value)
    elif "show history" in command or command.startswith("history"):
        return ("show_history", value)

    # Phase 12 export commands
    if "export" in command or "generate" in command or "print" in command:
        if "pdf" in command:
            return ("export_pdf", 0)
        elif "excel" in command or "xls" in command:
            return ("export_excel", 0)
        elif "print" in command or "html" in command:
            return ("print_result", 0)
    # ========================================
    # STRICT COMMANDS
    # ========================================
    STRICT_COMMANDS = {
        "scan": "scan_files",
        "read": "read_file",
        "ans": "read_answer",
        "answer": "read_answer",
        "open": "open_file",
        "close": "close_file",
        "location": "where_am_i",
        "where am i": "where_am_i",
        "current": "current_question",
        "status": "evaluation_status",
        "re-evaluate": "revaluate",
        "summary": "summary",
        "report": "summary",
        "show": "show_marks",
        "show marks": "show_marks",
        "total": "show_total_marks",
        "total marks": "show_total_marks",
        "give": "give_marks",
        "mark": "give_marks",
        "add": "add_marks",
        "plus": "add_marks",
        "reduce": "reduce_marks",
        "minus": "reduce_marks",
        "question": "go_to_question",
        "file": "open_file",
        "finish": "finish_evaluation",
        "done": "finish_evaluation",
        "complete": "finish_evaluation",
        "result": "show_result",
        "grade": "show_result",
        "next": "next",
        "previous": "previous",
        "repeat": "repeat",
        "help": "help",
        "more": "more_commands",
        "continue": "more_commands",
        "stop": "stop",
        "yes": "yes",
        "no": "no",
        # Phase 9 strict
        "attended": "attended_questions",
        "check": "check_answer",

        # Phase 10 strict
        "revaluate": "revaluate",
        "history": "show_history",
        "export_pdf": "export_pdf",
        "pdf": "export_pdf",
        "export_excel": "export_excel",
        "excel": "export_excel",
        "print_result": "print_result",
        "print": "print_result",
        "html": "print_result"
    }

    if command in STRICT_COMMANDS:
        return (STRICT_COMMANDS[command], value)

    # ========================================
    # FUZZY DETECTION
    # ========================================
    detected_command, score = search_commands(command, COMMAND_ALIASES)
    print(f"Detected: {detected_command}")
    print(f"Score: {score}")

    if score >= 75:
        return (detected_command, value)

    return ("unknown", 0)
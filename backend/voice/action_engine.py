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

from backend.parser.student_parser import (
    extract_student_details
)
from backend.evaluation.pending_action_handler import (
    start_pending_action,
    clear_pending_action
)

from backend.evaluation.db_integration import (

    save_student_to_db,
    save_marks_to_db,
    save_session_to_db

)
from backend.db.db_service import (

    load_session_from_db,

    load_evaluations_from_db

)
from backend.evaluation.result_engine import finalize_evaluation, get_spoken_result
from backend.db.db_service import save_final_result_to_db

from backend.evaluation.answer_key_engine import (
    load_answer_key_by_subject,
    get_attended_from_answers,
    get_section_breakdown,
    check_question,
    compare_answer
)
from backend.evaluation.result_engine import calculate_best_marks
from backend.config import get_subject_config
from backend.evaluation.revaluation_engine import confirm_revaluation_intent, confirm_revaluation
import os


# ============================================
#  ADD HELPER FUNCTION HERE (AFTER IMPORTS, BEFORE execute_action)
# ============================================

def get_section_best_total(section, question_marks):
    """
    Calculate the best N marks for a given section
    
    Section A: Best 5 of 7 (max 3 each) = max 15
    Section B: Best 5 of 7 (max 5 each) = max 25
    Section C: Best 2 of 3 (max 10 each) = max 20
    """
    
    # Collect all marks in this section
    marks_list = []
    max_per_question = 3 if section == "A" else (5 if section == "B" else 10)
    
    # Find all questions in this section
    for q_no, marks in question_marks.items():
        if q_no.startswith(section):
            marks_list.append(min(marks, max_per_question))
    
    # Sort descending
    marks_list.sort(reverse=True)
    
    # Take best N
    if section == "A":
        best_n = marks_list[:5]
    elif section == "B":
        best_n = marks_list[:5]
    elif section == "C":
        best_n = marks_list[:2]
    else:
        best_n = marks_list
    
    return sum(best_n)


# ============================================
# MAIN EXECUTE ACTION FUNCTION
# ============================================

def execute_action(intent, value):

    # --------------------------------
    # YES
    # --------------------------------

    if intent == "yes":
        # ============================================
        # PHASE 10: Check if revaluation confirmation
        # ============================================
    
        pending_reval = session.get("pending_revaluation", {})
    
        # Step 1: Teacher said "yes" to start revaluation
        if pending_reval and pending_reval.get("step") == "confirm":
            result = confirm_revaluation_intent()
            if result.get("error"):
                return result["message"]
            return result["message"]
            
        # ============================================
        # Step 2: Teacher said "yes" to confirm marks change
        # ============================================
        if pending_reval and pending_reval.get("step") == "change":
            pending_question = session.get("pending_question")
            if pending_question:
                # Get the pending value (new marks) from session
                new_marks = session.get("pending_value", 0)
                result = confirm_revaluation(pending_question, new_marks)
                if result.get("error"):
                    return result["message"]
                
                # Clear pending revaluation
                session["pending_revaluation"] = None
                session["pending_question"] = None
                session["pending_action"] = None
                session["pending_value"] = 0
                return result["message"]
            else:
                return "No pending revaluation found."

        # ============================================
        # EXISTING YES LOGIC (for give/add/reduce marks)
        # ============================================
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

        previous_marks = old_marks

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
            return "No pending action. Say help to see available commands."



        # SAVE MARKS (Only runs for give/add/reduce)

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

        # -------------------------
        # SAVE EVALUATION TO DB
        # -------------------------

        save_marks_to_db(

            session["register_number"],

            question_no,

            question_data["section"],

            new_marks

        )
        # -------------------------
        # SAVE SESSION TO DB
        # -------------------------

        save_session_to_db(

            session["register_number"],

            session["current_question"],

            session["total_marks"]

        )
        
        # CLEAR PENDING

        session["pending_action"] = None

        session["pending_value"] = 0

        # After saving marks, calculate and inform about Best of N
        from backend.evaluation.result_engine import calculate_best_marks
        
        temp_result = calculate_best_marks(session["question_marks"])
        
        # ============================================
        # FIX 1: Get TOTAL questions from parsed_questions
        # ============================================
        
        parsed_questions = session.get("parsed_questions", [])
        
        if question_data["section"] == "A":
            total_a = len([q for q in parsed_questions if q.get('section') == 'A'])
            best_n_info = f" Best 5 of {total_a} questions counted: {temp_result['section_a_total']} out of {temp_result['section_a_max']}."
        elif question_data["section"] == "B":
            total_b = len([q for q in parsed_questions if q.get('section') == 'B'])
            best_n_info = f" Best 5 of {total_b} questions counted: {temp_result['section_b_total']} out of {temp_result['section_b_max']}."
        elif question_data["section"] == "C":
            total_c = len([q for q in parsed_questions if q.get('section') == 'C'])
            best_n_info = f" Best 2 of {total_c} questions counted: {temp_result['section_c_total']} out of {temp_result['section_c_max']}."

        # ============================================
        # FIX 2: Use Best of N total, not raw sum
        # ============================================
        
        return (
            f"Question {question_no}. "
            f"Previous marks were {previous_marks}. "
            f"Updated marks are {new_marks}. "
            f"Total marks are {temp_result['total_marks']} out of {temp_result['max_marks']}. "
            f"{best_n_info}"
        )

    # --------------------------------
    # NO
    # --------------------------------

    if intent == "no":
        # ============================================
        # PHASE 10: Cancel revaluation if pending
        # ============================================
    
        pending_reval = session.get("pending_revaluation", {})
        if pending_reval:
            # There IS a pending revaluation - cancel it
            session["pending_revaluation"] = None
            session["pending_question"] = None
            return "Revaluation cancelled."
        else:
            # Cancel other pending actions
            session["pending_action"] = None
            session["pending_value"] = 0
            return "Operation cancelled."
        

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

        if session.get("register_number"):
            save_session_to_db(
                session["register_number"],
                session["current_question"],
                session["total_marks"]
            )

        current_q = session[
            "current_question"
        ]

        if current_q <= 0:
            
            return "Invalid question number"

        current_question_data = questions[
            current_q-1
        ]

        question_text=current_question_data[
            "question"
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


        response = (

            f"Section {section}. "

            f"Question {question_no}. "

            f"{question_text}. "

            f"Current marks are "

            f"{current_marks}"

        )

        session["last_spoken"] = response

        session["last_mode"] = "question"

        return response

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

        if session.get("register_number"):
            save_session_to_db(
                session["register_number"],
                session["current_question"],
                session["total_marks"]
            )

        current_q = session[
            "current_question"
        ]

        if current_q <= 0:
            
            return "Invalid question number"

        current_question_data = questions[
            current_q-1
        ]

        question_text=current_question_data[
            "question"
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

        response = (

            f"Section {section}. "

            f"Question {question_no}. "

            f"{question_text}. "

            f"Current marks are "

            f"{current_marks}"

        )

        session["last_spoken"] = response

        session["last_mode"] = "question"

        return response


    # --------------------------------
    # REPEAT
    # --------------------------------

    if intent == "repeat":

        # -------------------------
        # GET LAST SPOKEN CONTENT
        # -------------------------

        last_text = session.get(

            "last_spoken",

            ""

        )

        # -------------------------
        # NOTHING AVAILABLE
        # -------------------------

        if not last_text:

            return (

                "Nothing has been read yet"

        )

        # -------------------------
        # REPEAT LAST SPOKEN TEXT
        # -------------------------

        return last_text
    
    # --------------------------------
    # READ ANSWER
    # --------------------------------

    if intent == "read_answer":

        questions = session.get(

            "parsed_questions",

            []

        )

        if not questions:

            return (
                "No questions loaded"
            )

        current_q = session[
            "current_question"
        ]

        current_question_data = questions[
            current_q - 1
        ]

        question_no = current_question_data[
            "question_no"
        ]

        answer_text = current_question_data.get(
            "answer",
            ""
        )

        if not answer_text:

            return (

                f"No answer found for "

                f"question {question_no}"

            )

        response = (

            f"Answer for "

            f"question {question_no}. "

            f"{answer_text}"

        )

        session["last_spoken"] = response

        session["last_mode"] = "answer"

        return response   
            
    # --------------------------------
    # GO TO QUESTION
    # --------------------------------

    if intent == "go_to_question":

        if value <= 0:

            start_pending_action("go_to_question")

            session["awaiting_number"] = True

            return "Which question number?"

        questions = session.get("parsed_questions", [])

        if not questions:

            return "No questions loaded"

        target_index = None

        target_q_no = None
    
        # ============================================
        # FIX: Multiple methods to find question
        # ============================================
    
        # Method 1: Try exact match (A1, B4, etc.)
        for i, q in enumerate(questions):
            if q.get("question_no") == str(value):
                target_index = i + 1
                target_q_no = q.get("question_no")
                break
    
        # Method 2: Try ending match (A1 ends with 1)
        if not target_index:
            for i, q in enumerate(questions):
                if q.get("question_no").endswith(str(value)):
                    target_index = i + 1
                    target_q_no = q.get("question_no")
                    break
    
        # Method 3: Try numeric part match (A1 -> 1, B4 -> 4)
        if not target_index:
            import re
            for i, q in enumerate(questions):
                q_number = q.get("question_no", "")
                numeric_part = re.search(r'\d+', q_number)
                if numeric_part and int(numeric_part.group()) == value:
                    target_index = i + 1
                    target_q_no = q.get("question_no")
                    break
    
        # Method 4: Try by index (1-17)
        if not target_index and 1 <= value <= len(questions):
            target_index = value
            target_q_no = questions[value - 1].get("question_no")
    
        if not target_index:
            # Show available questions
            available = []
            for q in questions:
                available.append(q.get("question_no", ""))
        
            available_str = ", ".join(available[:10])
            if len(questions) > 10:
                available_str += f" and {len(questions) - 10} more"
            
            return f"Question {value} not found. Available questions: {available_str}. You can also use numbers 1 to {len(questions)}."

        session["current_question"] = target_index
    
        if session.get("register_number"):
            save_session_to_db(
                session["register_number"],
                session["current_question"],
                session["total_marks"]
            )

        current = questions[target_index - 1]

        section = current["section"]

        question_no = current["question_no"]

        question_text = current["question"]

        current_marks = session["question_marks"].get(question_no, 0)

        session["current_marks"] = current_marks
    
        session["awaiting_number"] = False

        session["pending_action"] = None

        response = (

            f"Moved to section {section}. "

            f"Question {question_no} (question {target_index} of {len(questions)}). "

            f"{question_text}. "

            f"Current marks {current_marks}"

        )

        session["last_spoken"] = response

        session["last_mode"] = "question"

        return response

    # --------------------------------
    # GIVE MARKS - WITH BEST OF N VALIDATION
    # --------------------------------

    if intent == "give_marks":
        # ============================================
        # PHASE 10: Check if this is for revaluation
        # ============================================
    
        pending_reval = session.get("pending_revaluation", {})
        if pending_reval and pending_reval.get("step") == "change":
            # This is a revaluation - store the value and return
            if value <= 0:
                return f"How many marks to give? (max {pending_reval.get('max_marks', 10)})"
            
            # Validate against revaluation max
            if value > pending_reval.get("max_marks", 10):
                return f"Cannot give {value} marks. Max for this section is {pending_reval.get('max_marks', 10)}."
        
            session["pending_action"] = "give_marks"
            session["pending_value"] = value
            return f"You want to give {value} marks to {session.get('pending_question')}. Say yes or no."
       

        # ============================================
        # VALIDATION: Check if file is loaded
        # ============================================

        questions = session.get("parsed_questions", [])
         
        if not questions:
            return "No questions loaded. Please open a file first."
    
        current_index = session.get("current_question", 1) - 1
        if current_index < 0 or current_index >= len(questions):
            return "Invalid question. Please navigate to a valid question."
    
        if value <= 0:
            start_pending_action("give_marks")
            return "How many marks?"

        questions = session["parsed_questions"]
        current_index = session["current_question"] - 1
        current_question = questions[current_index]
        question_no = current_question["question_no"]
        section = current_question["section"]

        # --------------------------------
        # STEP 1: Check PER-QUESTION LIMIT
        # --------------------------------

        if section == "A":
            max_marks = 3
            section_max = 15
            best_n_count = 5
        elif section == "B":
            max_marks = 5
            section_max = 25
            best_n_count = 5
        elif section == "C":
            max_marks = 10
            section_max = 20
            best_n_count = 2
        else:
            max_marks = 10
            section_max = 999
            best_n_count = 999

        if value > max_marks:
            return f"Question {question_no} has max {max_marks} marks. You gave {value}. Please give up to {max_marks} marks."
        # --------------------------------
        # STEP 2: Calculate current BEST N total
        # --------------------------------
        
        # Create a copy of question_marks with the new marks temporarily added
        temp_marks = session["question_marks"].copy()
        temp_marks[question_no] = value
        
        # Calculate best N total with new marks
        best_n_total = get_section_best_total(section, temp_marks)
        
        # Calculate current best N total (without new marks)
        current_best_n = get_section_best_total(section, session["question_marks"])
        
        # --------------------------------
        # STEP 3: Check if best N total exceeds section max
        # --------------------------------
        
        total_questions_in_section = 0
        for q_no in session["question_marks"]:
            if q_no.startswith(section):
                total_questions_in_section += 1
        # Add the current question if not already counted
        if question_no not in session["question_marks"]:
            total_questions_in_section += 1
        
        if best_n_total > section_max:
            return (
                f"Section {section} maximum is {section_max} marks. "
                f"Best {best_n_count} out of {total_questions_in_section} questions will be counted. "
                f"Current best total is {current_best_n}. "
                f"Giving {value} marks would make it {best_n_total}, which exceeds the limit."
            )
        
        # --------------------------------
        # STEP 4: Inform teacher about Best of N rule
        # --------------------------------
        
        warning_message = ""
        if total_questions_in_section > best_n_count:
            warning_message = f" Note: Only best {best_n_count} out of {total_questions_in_section} questions will count toward final total."

        # --------------------------------
        # STEP 5: Set pending action
        # --------------------------------

        session["pending_action"] = "give_marks"
        session["pending_value"] = value

        return (
            f"You want to give {value} marks to {question_no}. "
            f"Say yes or no.{warning_message}"
        )

    # --------------------------------
    # ADD MARKS - WITH BEST OF N VALIDATION
    # --------------------------------

    if intent == "add_marks":
        # ============================================
        # PHASE 10: Check if this is for revaluation
        # ============================================
    
        pending_reval = session.get("pending_revaluation", {})
        if pending_reval and pending_reval.get("step") == "change":
            # This IS a revaluation - allow it!
            if value <= 0:
                return f"How many marks to add? (current: {session['current_marks']})"
        
            # Calculate new marks
            current_marks = session["current_marks"]
            max_marks = pending_reval.get("max_marks", 10)
            new_marks = current_marks + value
        
            if new_marks > max_marks:
                remaining = max_marks - current_marks
                return f"Cannot add {value}. Current: {current_marks}, Max: {max_marks}. You can only add up to {remaining}."
        
            # Store for confirmation
            session["pending_action"] = "add_marks"
            session["pending_value"] = value
            return f"You want to add {value} marks to {session.get('pending_question')}. Current: {current_marks}, Will become: {new_marks}. Say yes or no."
    
        # ============================================
        # VALIDATION: Check if file is loaded
        # ============================================
    
        questions = session.get("parsed_questions", [])
        if not questions:
            return "No questions loaded. Please open a file first."
    
        current_index = session.get("current_question", 1) - 1
        if current_index < 0 or current_index >= len(questions):
            return "Invalid question. Please navigate to a valid question."
        
        if value <= 0:
            start_pending_action("add_marks")
            return "How many marks to add?"

        questions = session["parsed_questions"]
        current_index = session["current_question"] - 1
        current_question = questions[current_index]
        question_no = current_question["question_no"]
        section = current_question["section"]
        current_marks = session["current_marks"]

        # --------------------------------
        # STEP 1: Check PER-QUESTION LIMIT
        # --------------------------------

        if section == "A":
            max_marks = 3
            section_max = 15
            best_n_count = 5
        elif section == "B":
            max_marks = 5
            section_max = 25
            best_n_count = 5
        elif section == "C":
            max_marks = 10
            section_max = 20
            best_n_count = 2
        else:
            max_marks = 10
            section_max = 999
            best_n_count = 999

        future_marks = current_marks + value

        if future_marks > max_marks:
            remaining = max_marks - current_marks
            if remaining <= 0:
                return f"Question {question_no} already has maximum {max_marks} marks. Cannot add more."
            return (
                f"Question {question_no} currently has {current_marks} out of {max_marks} marks. "
                f"You can only add up to {remaining} marks. "
                f"Say 'add {remaining}' or 'give {max_marks}' to set maximum."
            )

        # --------------------------------
        # STEP 2: Calculate current BEST N total
        # --------------------------------
        
        # Create a copy of question_marks with the new marks temporarily added
        temp_marks = session["question_marks"].copy()
        temp_marks[question_no] = future_marks
        
        # Calculate best N total with new marks
        best_n_total = get_section_best_total(section, temp_marks)
        
        # Calculate current best N total (without new marks)
        current_best_n = get_section_best_total(section, session["question_marks"])
        
        # --------------------------------
        # STEP 3: Check if best N total exceeds section max
        # --------------------------------
        
        total_questions_in_section = 0
        for q_no in session["question_marks"]:
            if q_no.startswith(section):
                total_questions_in_section += 1
        
        if best_n_total > section_max:
            return (
                f"Section {section} maximum is {section_max} marks. "
                f"Best {best_n_count} out of {total_questions_in_section} questions will be counted. "
                f"Current best total is {current_best_n}. "
                f"Adding {value} marks would make it {best_n_total}, which exceeds the limit."
            )
        
        # --------------------------------
        # STEP 4: Inform teacher about Best of N rule
        # --------------------------------
        
        warning_message = ""
        if total_questions_in_section > best_n_count:
            warning_message = f" Note: Only best {best_n_count} out of {total_questions_in_section} questions will count toward final total."

        # --------------------------------
        # STEP 5: Set pending action
        # --------------------------------

        session["pending_action"] = "add_marks"
        session["pending_value"] = value

        return (
            f"You want to add {value} marks to {question_no}. "
            f"Current marks will become {future_marks}. "
            f"Say yes or no.{warning_message}"
        )

    # --------------------------------
    # REDUCE MARKS
    # --------------------------------

    if intent == "reduce_marks":
        # ============================================
        # PHASE 10: Check if this is for revaluation
        # ============================================
    
        pending_reval = session.get("pending_revaluation", {})
        if pending_reval and pending_reval.get("step") == "change":
            # This IS a revaluation - allow it!
            if value <= 0:
                return f"How many marks to reduce? (current: {session['current_marks']})"
        
            # Calculate new marks
            current_marks = session["current_marks"]
            new_marks = current_marks - value
        
            if new_marks < 0:
                return f"Cannot reduce by {value}. Current marks are only {current_marks}."
        
            # Store for confirmation
            session["pending_action"] = "reduce_marks"
            session["pending_value"] = value
            return f"You want to reduce {value} marks from {session.get('pending_question')}. Current: {current_marks}, Will become: {new_marks}. Say yes or no."
    
        # ============================================
        # VALIDATION: Check if file is loaded
        # ============================================
    
        questions = session.get("parsed_questions", [])
        if not questions:
            return "No questions loaded. Please open a file first."
    
        current_index = session.get("current_question", 1) - 1
        if current_index < 0 or current_index >= len(questions):
            return "Invalid question. Please navigate to a valid question."
        if value <= 0:

            start_pending_action(
                "reduce_marks"
            )

            return "How many marks to reduce?"
        # ============================================
        # FIX 1: Check if current marks are already 0
        # ============================================
        
        current_marks = session["current_marks"]
        
        if current_marks == 0:
            return "Cannot reduce marks. Current marks are already 0." 
        
        # ============================================
        # FIX 2: Check if trying to reduce more than available
        # ============================================
        
        if value > current_marks:
            return f"Question {question_no} currently has {current_marks} marks. Cannot reduce by {value}. You can only reduce up to {current_marks}."  
        
        # ============================================
        # Calculate future marks (now always non-negative)
        # ============================================
        future_marks = current_marks - value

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

        current_index = (
            session["current_question"] - 1
        )

        current_question = questions[
            current_index
        ]

        question_no = current_question[
            "question_no"
        ]

        section = current_question[
            "section"
        ]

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

        current_index = (
            session["current_question"] - 1
        )

        current_question = questions[
            current_index
        ]

        question_no = current_question[
            "question_no"
        ]

        section = current_question[
            "section"
        ]

        marks = session[
            "question_marks"
        ].get(
            question_no,
            0
        )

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

        total_questions = len(
            questions
        )

        completed_questions = len(
            session["question_marks"]
        )

        percentage = round(

            (
                completed_questions
                /
                total_questions
            ) * 100,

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
        session["current_file_name"] = os.path.basename(latest)

        # Call execute_action recursively with "read_file" intent to load the file details dynamically
        read_response = execute_action("read_file", None)

        file_id = None
        indexed_files = session.get("available_files", {})
        if not indexed_files:
            indexed_files = build_file_index()
            session["available_files"] = indexed_files

        for k, v in indexed_files.items():
            if isinstance(v, dict):
                if v["path"] == latest:
                    file_id = k
                    break
            elif v == latest:
                file_id = k
                break

        return (
            
            "Latest file opened successfully. " + read_response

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
            indexed_files = build_file_index()
            session["available_files"] = indexed_files

        if not indexed_files:

            return (

                "Please scan files first"

            )

        if value <= 0:

            start_pending_action(
                "open_file"
            )

            return "Which file number?"

        if value not in indexed_files:

            return "Invalid file number"

        selected = indexed_files[value]

        if isinstance(selected, dict):
            file_path = selected["path"]
            file_name = selected["name"]
        else:
            file_path = selected
            file_name = os.path.basename(file_path)

        session["current_file"] = file_path
        session["current_file_name"] = file_name

        # Call execute_action recursively with "read_file" intent to load the file details dynamically
        read_response = execute_action("read_file", None)

        return (

            f"Opened file {value}.{file_name}. {read_response}"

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
        # EXTRACT STUDENT DETAILS
        # --------------------------------

        details = extract_student_details(text)

        print("========== DETAILS ==========")
        print(details)
        print("=============================")

        session["student_name"] = (

            details["student_name"]
        
        )

        session["register_number"] = (

            details["register_number"]

        )

        session["subject"] = (

            details["subject"]

        )
        save_student_to_db(

            details["student_name"],

            details["register_number"],

            details["subject"]

        ) 
        # ============================================
        # AUTO-LOAD ANSWER KEY BY SUBJECT ← ADD THIS
        # ============================================
        
        from backend.evaluation.answer_key_engine import load_answer_key_by_subject
        
        subject = session.get("subject", "")
        if subject:
            answer_key = load_answer_key_by_subject(subject)
            if answer_key:
                session["answer_key"] = answer_key
                print(f" Answer key loaded for {subject}")
            else:
                print(f" No answer key found for {subject}")
        # -------------------------
        # LOAD PREVIOUS SESSION
        # -------------------------

        saved_session =load_session_from_db(details["register_number"] )  

        saved_marks = load_evaluations_from_db(details["register_number"] )

       
        # --------------------------------
        # PARSE QUESTIONS
        # --------------------------------


        parsed = parse_questions(text)


        # --------------------------------
        # QUESTION LIST DEBUG
        # --------------------------------


        print("========== ALL QUESTIONS ==========")

        for i, q in enumerate(parsed):

            print(
                f"{i+1} -> "
                f"{q['question_no']} | "
                f"{q['section']}"
            )

        print("===================================")

        session["parsed_questions"] = (
            parsed
        )

        # --------------------------------
        # EMPTY CHECK
        # --------------------------------

        if len(parsed) == 0:

            return (
                "No questions detected"
            )

        # --------------------------------
        # MAXIMUM MARKS FOR THIS PAPER
        # --------------------------------

        session["maximum_marks"] = 60

        # --------------------------------
        # RESTORE SAVED MARKS
        # --------------------------------

        session["question_marks"] = {}

        for item in saved_marks:

            session["question_marks"][item.question_no]=item.marks

        # --------------------------------
        # RESTORE TOTAL MARKS
        # --------------------------------

        from backend.evaluation.result_engine import calculate_best_marks

        temp_result = calculate_best_marks(session["question_marks"])
        session["total_marks"] = temp_result["total_marks"]
        
        # --------------------------------
        # RESTORE CURRENT QUESTION
        # --------------------------------

        if saved_session:

            session["current_question"] = (

                saved_session.current_question

            )

        else:

            session["current_question"] = 1
        
        # --------------------------------
        # RESTORE CURRENT MARKS
        # --------------------------------

        current_index = (

            session["current_question"] - 1

        )

        if current_index < 0:

            current_index = 0

        if current_index < len(parsed):

            current_question = parsed[
                current_index
            ]

            question_no = current_question[
                "question_no"
            ]
            current_question_text = current_question[
            "question"
            ]

            current_section = current_question[
            "section"
            ]

            session["current_marks"] = (

                session["question_marks"]

                .get(question_no, 0)

            )

        else:

            current_question=parsed[-1]

            question_no = current_question[
                "question_no"
            ]

            session["current_question"]=1
            session["current_marks"] = 0


        # --------------------------------
        # READ FIRST QUESTION
        # --------------------------------

        # ============================================
        # FIX: Use Best of N total in response
        # ============================================

        from backend.evaluation.result_engine import calculate_best_marks
        temp_result = calculate_best_marks(session["question_marks"])
        
        # Also update session total to Best of N
        session["total_marks"] = temp_result["total_marks"]

        response = (
            f"Opened answer sheet of "
            f"{session['student_name']}. "
            f"Recovered previous session. "
            f"Section {current_question['section']}. "
            f"Question {question_no}. "
            f"{current_question['question']}. "
            f"Current marks "
            f"{session['current_marks']}. "
            f"Total marks "
            f"{temp_result['total_marks']} "
            f"out of "
            f"{session['maximum_marks']}."
        )   
        
        session["last_spoken"] = response
        session["last_mode"] = "question"
        
        return response     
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
    # READ SUMMARY - IMPROVED VERSION
    # --------------------------------

    if intent == "summary":

        student_name = session.get("student_name", "Unknown Student")
        register_number = session.get("register_number", "Unknown Register Number")
        question_marks = session.get("question_marks", {})
        parsed_questions = session.get("parsed_questions", [])

        if not question_marks:
            return "No questions have been evaluated yet"

        # ============================================
        # FIX 1: Get TOTAL questions from parsed_questions
        # ============================================
        
        total_a_questions = len([q for q in parsed_questions if q.get('section') == 'A'])
        total_b_questions = len([q for q in parsed_questions if q.get('section') == 'B'])
        total_c_questions = len([q for q in parsed_questions if q.get('section') == 'C'])

        # ============================================
        # GROUP QUESTIONS BY SECTION
        # ============================================
        
        section_a_marks = {}
        section_b_marks = {}
        section_c_marks = {}
        
        for q_no, marks in question_marks.items():
            if q_no.startswith("A"):
                section_a_marks[q_no] = marks
            elif q_no.startswith("B"):
                section_b_marks[q_no] = marks
            elif q_no.startswith("C"):
                section_c_marks[q_no] = marks
        
        # Sort each section by question number
        section_a_sorted = sorted(section_a_marks.items())
        section_b_sorted = sorted(section_b_marks.items())
        section_c_sorted = sorted(section_c_marks.items())
        
        # ============================================
        # GET BEST OF N INFO FROM RESULT ENGINE
        # ============================================
        
        from backend.evaluation.result_engine import calculate_best_marks
        
        temp_result = calculate_best_marks(question_marks)
        
        # ============================================
        # BUILD RESPONSE
        # ============================================
        
        response = f"Student {student_name}. Register number {register_number}. "
        
        # --------------------------------
        # SECTION A SUMMARY
        # --------------------------------
        
        if section_a_sorted:
            response += "Section A. "
            for q_no, marks in section_a_sorted:
                response += f"Question {q_no}: {marks} marks. "
            
            # FIX 2: Always show Best of N with TOTAL questions from paper
            response += f"Best 5 of {total_a_questions} questions: {temp_result['section_a_total']} out of {temp_result['section_a_max']}. "
        
        # --------------------------------
        # SECTION B SUMMARY
        # --------------------------------
        
        if section_b_sorted:
            response += "Section B. "
            for q_no, marks in section_b_sorted:
                response += f"Question {q_no}: {marks} marks. "
            
            # FIX 3: Always show Best of N with TOTAL questions from paper
            response += f"Best 5 of {total_b_questions} questions: {temp_result['section_b_total']} out of {temp_result['section_b_max']}. "
        
        # --------------------------------
        # SECTION C SUMMARY
        # --------------------------------
        
        if section_c_sorted:
            response += "Section C. "
            for q_no, marks in section_c_sorted:
                response += f"Question {q_no}: {marks} marks. "
            
            # FIX 4: Always show Best of N with TOTAL questions from paper
            response += f"Best 2 of {total_c_questions} questions: {temp_result['section_c_total']} out of {temp_result['section_c_max']}. "
        
        # --------------------------------
        # TOTAL MARKS
        # --------------------------------
        
        # FIX 5: Use Best of N total ONLY, not session['total_marks']
        response += (
            f"Total marks: {temp_result['total_marks']} out of {temp_result['max_marks']}. "
            f"Percentage: {temp_result['percentage']} percent. "
            f"Grade: {temp_result['grade']}. {temp_result['grade_description']}."
        )
        
        session["last_spoken"] = response
        session["last_mode"] = "summary"
        
        return response

    
    # --------------------------------
    # PHASE 8: FINISH EVALUATION
    # --------------------------------

    if intent == "finish_evaluation":
        
        if not session.get("parsed_questions"):
            return "No answer sheet loaded. Please open a file first."
        
        if len(session.get("question_marks", {})) == 0:
            return "No marks assigned yet. Please evaluate at least one question before finishing."
        
        result = finalize_evaluation()
        
        if result.get("error"):
            return result["message"]
        
        # Save to database
        save_final_result_to_db(
            session.get("register_number"),
            result
        )
        
        response = get_spoken_result()
        
        session["last_spoken"] = response
        session["last_mode"] = "result"
        
        return response

    # --------------------------------
    # PHASE 8: SHOW RESULT
    # --------------------------------

    if intent == "show_result":
        
        if not session.get("evaluation_finished"):
            return "Evaluation not completed yet. Say finish evaluation first."
        
        response = get_spoken_result()
        
        session["last_spoken"] = response
        session["last_mode"] = "result"
        
        return response


    # ============================================
    # PHASE 9: LOAD ANSWER KEY
    # ============================================

    if intent == "load_answer_key":
        from backend.evaluation.answer_key_engine import load_answer_key_by_subject
        
        subject = session.get("subject", "")
        if not subject:
            return "Subject not detected. Please open a file first."
        
        answer_key = load_answer_key_by_subject(subject)
        
        if answer_key:
            session["answer_key"] = answer_key
            return f"Answer key loaded for {subject}. {len(answer_key)} questions found."
        else:
            return f"No answer key found for {subject}. Please add answer key file."

    # ============================================
    # PHASE 9: ATTENDED QUESTIONS
    # ============================================

    if intent == "attended_questions":
        from backend.evaluation.answer_key_engine import get_attended_from_answers, get_section_breakdown
        
        
        parsed_questions = session.get("parsed_questions", [])

        # DEBUG: Print all answers
        print("\n=== DEBUG: Answers ===")
        for q in parsed_questions:
            q_no = q.get("question_no")
            answer = q.get("answer", "")
            print(f"Q{q_no}: '{answer}' (len: {len(answer)})")
        print("======================\n")
    
        attended, unattended = get_attended_from_answers()
        if not parsed_questions:
            return "No questions loaded. Please open a file first."
        
        attended, unattended = get_attended_from_answers()
        
        if not attended:
            return "Student has not attempted any questions."
            
        if not unattended:
            response = "All questions are attended."
            session["last_spoken"] = response
            return response
        
        total_questions = len(parsed_questions)
        attended_count = len(attended)
        unattended_count = len(unattended)
        
        response = f"Attended {attended_count} out of {total_questions} questions. "
        
        sections = {"A": [], "B": [], "C": []}
        for q in attended:
            if q.startswith("A"):
                sections["A"].append(q)
            elif q.startswith("B"):
                sections["B"].append(q)
            elif q.startswith("C"):
                sections["C"].append(q)
        
        for section, questions in sections.items():
            if questions:
                response += f"Section {section}: "
                for q in questions:
                    response += f"{q}, "
        
        breakdown = get_section_breakdown()
        response += f"Section A: {breakdown['A']['total']} out of {breakdown['A']['max']}. "
        response += f"Section B: {breakdown['B']['total']} out of {breakdown['B']['max']}. "
        response += f"Section C: {breakdown['C']['total']} out of {breakdown['C']['max']}."
        
        if unattended:
            response += f" Skipped {unattended_count} questions: "
            for q in unattended[:5]:
                response += f"{q}, "
            if unattended_count > 5:
                response += f"and {unattended_count - 5} more."
        
        session["last_spoken"] = response
        return response
    

    # ============================================
    # PHASE 9: CHECK ANSWER
    # ============================================

    if intent == "check_answer":
        from backend.evaluation.answer_key_engine import check_question
        
        answer_key = session.get("answer_key", {})
        if not answer_key:
            return "No answer key loaded. Say load answer key to load one."
        
        questions = session.get("parsed_questions", [])
        if not questions:
            return "No questions loaded."
        
        current_q = session.get("current_question", 1)
        if current_q > len(questions):
            return "Invalid question."
        
        q_data = questions[current_q - 1]
        q_no = q_data.get("question_no")
        
        result = check_question(q_no)
        
        if result.get("error"):
            return result["message"]
        
        session["last_answer_check"] = result
        

        # ============================================
        # FIX: Smart voice output
        # ============================================
        
        # Shorten for voice if too long
        student_display = result['student_answer']
        expected_display = result['expected_answer']
    
        # If answer is too long for voice, summarize
        if len(student_display) > 300:
            # Take first 150 chars + last 50 chars for context
            student_display = student_display[:150] + "... (long answer) ..." + student_display[-50:]
    
        if len(expected_display) > 200:
            expected_display = expected_display[:150] + "... (full key in file) ..." + expected_display[-50:]
    
        # Build response
        response = (
            f"Question {q_no}. "
            f"Expected answer: {expected_display}. "
            f"Student answer: {student_display}. "
            f"Similarity: {round(result['similarity'], 2)}%. "
            f"{result['suggestion']}"
        )
    
        # If student wrote more, acknowledge it (with safe defaults)
        if result.get('is_longer', False):
            word_count_student = result.get('word_count_student', 0)
            word_count_expected = result.get('word_count_expected', 0)
            if word_count_student > 0 and word_count_expected > 0:
                response += f" Student wrote {word_count_student} words, expected {word_count_expected} words."
    
        session["last_spoken"] = response
        return response

    # ============================================
    # PHASE 10: REVALUATE
    # ============================================

    if intent == "revaluate":
        from backend.evaluation.revaluation_engine import start_revaluation, cancel_revaluation

        if not session.get("parsed_questions"):
            return "No questions loaded. Please open a file first."

        if value <= 0:
            start_pending_action("revaluate")
            session["awaiting_number"] = True
            return "Which question number to revaluate?"

        questions = session.get("parsed_questions", [])
        q_no = None
        q_index = 0
        section = ""
        max_marks = 0
    
        # ============================================
        # FIX 1: Import config here
        # ============================================
        from backend.config import get_subject_config
        config = get_subject_config(session.get("subject", ""))
    
        # ============================================
        # FIX 2: Multiple methods to find question
        # ============================================
    
        # Method 1: Try exact match (A1, B4, etc.)
        for i, q in enumerate(questions):
            if q.get("question_no") == str(value):
                q_no = q.get("question_no")
                q_index = i + 1
                section = q.get("section", "")
                break
    
        # Method 2: Try ending match (A1 ends with 1)
        if not q_no:
            for i, q in enumerate(questions):
                if q.get("question_no").endswith(str(value)):
                    q_no = q.get("question_no")
                    q_index = i + 1
                    section = q.get("section", "")
                    break
    
        # Method 3: Try numeric part match (A1 -> 1, B4 -> 4)
        if not q_no:
            import re
            for i, q in enumerate(questions):
                q_number = q.get("question_no", "")
                numeric_part = re.search(r'\d+', q_number)
                if numeric_part and int(numeric_part.group()) == value:
                    q_no = q_number
                    q_index = i + 1
                    section = q.get("section", "")
                    break
    
        # Method 4: Try by index (1-17)
        if not q_no and 1 <= value <= len(questions):
            q_index = value
            q_data = questions[value - 1]
            q_no = q_data.get("question_no")
            section = q_data.get("section", "")
    
        if not q_no:
            # Show available questions
            available = []
            for q in questions:
                available.append(q.get("question_no", ""))
        
            available_str = ", ".join(available[:10])
            if len(questions) > 10:
                available_str += f" and {len(questions) - 10} more"
            
            return f"Question {value} not found. Available questions: {available_str}. You can also use numbers 1 to {len(questions)}."

        # Set current question
        session["current_question"] = q_index

        if session.get("register_number"):
            save_session_to_db(
                session["register_number"],
                session["current_question"],
                session["total_marks"]
            )

        # Get max marks for this section
        if section == "A":
            max_marks = config.get("per_question_a", 3)
        elif section == "B":
            max_marks = config.get("per_question_b", 5)
        elif section == "C":
            max_marks = config.get("per_question_c", 10)
        else:
            max_marks = 10

        # Get evidence
        evidence = session.get("last_answer_check", {})
        if evidence.get("question_no") != q_no:
            from backend.evaluation.answer_key_engine import check_question
            evidence = check_question(q_no)
            if evidence.get("error"):
                evidence = {
                "question_no": q_no,
                "student_answer": "Check answer first for detailed comparison.",
                "expected_answer": "Check answer first for detailed comparison.",
                "similarity": 0,
                "suggestion": "Please check answer first for detailed comparison."
            }
            else:
                session["last_answer_check"] = evidence

        old_marks = session["question_marks"].get(q_no, 0)
        old_total = session.get("total_marks", 0)

        session["pending_revaluation"] = {
            "question_no": q_no,
            "old_marks": old_marks,
            "old_total": old_total,
            "evidence": evidence,
            "step": "confirm",
            "section": section,
            "max_marks": max_marks
        }
        session["pending_question"] = q_no
    
        # ============================================
        # FIX 3: Clear awaiting_number flag
        # ============================================
        session["awaiting_number"] = False
        session["pending_action"] = None

        return (
            f"Revaluating {q_no} (question {q_index} of {len(questions)}). "
            f"Current marks: {old_marks}. "
            f"Current total: {old_total} out of {session['maximum_marks']}. "
            f"Section {section}: max {max_marks} marks. "
            f"Similarity: {evidence.get('similarity', 0)}%. "
            f"{evidence.get('suggestion', '')}. "
            f"Do you want to change the marks? Say yes or no."
        )
    # ============================================
    # PHASE 10: SHOW HISTORY
    # ============================================

    if intent == "show_history":
        from backend.evaluation.revaluation_engine import get_revaluation_history, format_history_for_voice
        
        register_number = session.get("register_number")
        if not register_number:
            return "No student loaded. Please open a file first."
    
        # ============================================
        # FIX: Proper question filtering
        # ============================================
    
        questions = session.get("parsed_questions", [])
    
        if value > 0:
            # Try to find the question by number or name
            q_no = None
            for q in questions:
                if q.get("question_no").endswith(str(value)):
                    q_no = q.get("question_no")
                    break
                if q.get("question_no") == str(value):
                    q_no = q.get("question_no")
                    break
                import re
                numeric_part = re.search(r'\d+', q.get("question_no", ""))
                if numeric_part and int(numeric_part.group()) == value:
                    q_no = q.get("question_no")
                    break
        
            if not q_no:
                return f"Question {value} not found."
        else:
            q_no = None
    
        records = get_revaluation_history(register_number, q_no)
    
        if not records:
            if q_no:
                return f"No revaluation history found for {q_no}."
            return "No revaluation history found for this student."
    
        response = format_history_for_voice(records)
        session["last_spoken"] = response
        return response

  
    # --------------------------------
    # HELP 
    # --------------------------------

    if intent == "help":
    
        # ============================================
        # NO WELCOME GUIDE - Already spoken on launch
        # ============================================
    
        session["help_categories"] = [
            ("Navigation", "next, previous, repeat, question"),
            ("Reading", "answer, check"),
            ("Marks", "give, add, reduce, marks, total"),
            ("Files", "scan, open, read, close, load answer key"),
            ("Evaluation", "where, status, summary"),
            ("Results", "finish, result"),
            ("Revaluation", "revaluate, history"), 
            ("Export", "export pdf, export excel, print result"),
            ("System", "help, more, stop, yes, no")
        ]
    
        session["help_index"] = 0
        category, commands = session["help_categories"][0]
        return f"Help. {category} commands: {commands}. Say more commands for next category."


    # --------------------------------
    # MORE COMMANDS (Next category)
    # --------------------------------

    if intent == "more_commands":
        help_index = session.get("help_index", 0)
        help_categories = session.get("help_categories", [])
        
        if not help_categories:
            return "No help available. Say help to start."
        
        help_index += 1
        session["help_index"] = help_index
        
        if help_index >= len(help_categories):
            session["help_index"] = 0
            return "End of help. Say help to start over."
        
        category, commands = help_categories[help_index]
        return f"{category} commands: {commands}. Say more commands for next."

    # --------------------------------
    # EXPORT EXCEL
    # --------------------------------
    if intent == "export_excel":
        register = session.get("register_number")
        if not register:
            return "No active session to export. Please open a student file."
        return f"Excel report generated. Download from /api/export/excel/{register}"

    # --------------------------------
    # EXPORT PDF
    # --------------------------------
    if intent == "export_pdf":
        register = session.get("register_number")
        if not register:
            return "No active session to export. Please open a student file."
        return f"PDF report generated. Download from /api/export/pdf/{register}"

    # --------------------------------
    # PRINT RESULT
    # --------------------------------
    if intent == "print_result":
        register = session.get("register_number")
        if not register:
            return "No active session to print. Please open a student file."
        return f"Print page opened. Print from /api/export/html/{register}"

    # --------------------------------
    # STOP
    # --------------------------------

    if intent == "stop":
        return "Stopping voice assistant"


    # --------------------------------
    # UNKNOWN
    # --------------------------------

    return (
        "Command not recognized. "
        "Please repeat your command "
        "or say help."
    )
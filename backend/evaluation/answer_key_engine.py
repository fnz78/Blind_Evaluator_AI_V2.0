from rapidfuzz import fuzz
from backend.voice.session_state import session
from backend.config import get_subject_config, ANSWER_KEY_DIR
import re


# ============================================
# KEYWORD EXTRACTION
# ============================================

def extract_keywords(text):
    """Extract important keywords from text"""
    if not text:
        return set()
    
    text = text.lower()
    text = re.sub(r'[^\w\s]', '', text)
    words = text.split()
    
    stop_words = {'a', 'an', 'the', 'is', 'are', 'was', 'were', 'of', 'to', 'for',
                  'with', 'on', 'at', 'from', 'by', 'in', 'into', 'through',
                  'during', 'including', 'which', 'what', 'where', 'when', 'why',
                  'how', 'this', 'that', 'these', 'those', 'then', 'than', 'so',
                  'very', 'such', 'both', 'each', 'either', 'neither', 'some',
                  'any', 'no', 'every', 'all', 'most', 'few', 'many', 'much',
                  'more', 'less', 'also', 'only', 'just', 'about', 'after',
                  'before', 'without', 'among', 'between', 'around', 'throughout'}
    
    keywords = [w for w in words if w not in stop_words and len(w) > 2]
    return set(keywords)


def keyword_match_score(student_answer, expected_answer):
    """Calculate similarity based on keyword presence"""
    expected_keywords = extract_keywords(expected_answer)
    student_keywords = extract_keywords(student_answer)
    
    if not expected_keywords:
        return 0, [], expected_keywords
    
    matched = expected_keywords.intersection(student_keywords)
    missing = expected_keywords - student_keywords
    score = (len(matched) / len(expected_keywords)) * 100 if expected_keywords else 0
    
    return score, matched, missing


# ============================================
# SECTION HELPERS
# ============================================

def get_max_marks_for_question(question_no):
    """Get maximum marks for a question based on section"""
    if question_no and question_no.startswith("A"):
        return 3
    elif question_no and question_no.startswith("B"):
        return 5
    elif question_no and question_no.startswith("C"):
        return 10
    else:
        return 10


def get_section_name(question_no):
    """Get section name"""
    if question_no and question_no.startswith("A"):
        return "A"
    elif question_no and question_no.startswith("B"):
        return "B"
    elif question_no and question_no.startswith("C"):
        return "C"
    else:
        return "Unknown"


# ============================================
# LOAD ANSWER KEY
# ============================================

def load_answer_key(file_path):
    """Load answer key from file - uses ANSWER KEY PARSER"""
    import os
    
    if not os.path.exists(file_path):
        print(f" File does not exist: {file_path}")
        return None
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
        
        if not text:
            print(" File is empty")
            return None
        
        # ============================================
        # USE SEPARATE ANSWER KEY PARSER
        # ============================================
        
        from backend.parser.answer_key_parser import parse_answer_key
        answer_key = parse_answer_key(text)
        
        if answer_key:
            print(f" Loaded {len(answer_key)} answer keys")
        else:
            print(" No answer keys found in file")
        
        return answer_key
        
    except Exception as e:
        print(f" Error loading answer key: {e}")
        return None


# ============================================
# LOAD ANSWER KEY BY SUBJECT
# ============================================

def load_answer_key_by_subject(subject):
    """Load answer key based on subject"""
    import os
    from backend.config import ANSWER_KEY_DIR
    
    if not subject:
        print("No subject provided")
        return None
    
    subject_upper = subject.upper()
    config = get_subject_config(subject_upper)
    filename = config.get("answer_key_file", "default_answer_key.txt")
    
    # Build full path
    file_path = os.path.join(ANSWER_KEY_DIR, filename)
    print(f" Looking for: {file_path}")
    
    # Check if file exists
    if not os.path.exists(file_path):
        print(f" File not found: {file_path}")
        return None
    
    # Load the answer key
    result = load_answer_key(file_path)
    
    if result:
        print(f" Loaded {len(result)} answer keys")
    else:
        print(f" Failed to load from: {file_path}")
    
    return result

# ============================================
# GET ATTENDED QUESTIONS FROM ANSWER TEXT
# ============================================

def get_attended_from_answers():
    """
    Get attended questions based on ANSWER TEXT, not marks.
    This works BEFORE any marks are given.
    """
    parsed_questions = session.get("parsed_questions", [])
    
    attended = []
    unattended = []
    
    #  CORRECT: Proper skip detection
    for q in parsed_questions:
        q_no = q.get("question_no")
        answer = q.get("answer", "")
        
        #  CORRECT: Clean the answer properly
        if answer is None:
            clean_answer = ""
        else:
            clean_answer = str(answer).strip()
        
        #  CORRECT: Check if empty
        # This catches: "", " ", "\n", "\r\n", "\t", etc.
        if not clean_answer:
            unattended.append(q_no)
        else:
            #  CORRECT: Check for skip keywords
            skip_words = ["skipped", "not attempted", "na", "nil", "none", "-"]
            if clean_answer.lower() in skip_words:
                unattended.append(q_no)
            else:
                attended.append(q_no)
    
    return sorted(attended), sorted(unattended)


# ============================================
# COMPARE ANSWER - UPDATED WITH KEYWORD MATCHING
# ============================================

def compare_answer(student_answer, expected_answer, question_no=""):
    """Combined: RapidFuzz + Keyword matching with smart suggestion"""
    
    if not student_answer or student_answer.strip() == "":
        return {"similarity": 0, "suggestion": "Question skipped", "skipped": True}
    
    if not expected_answer:
        return {"similarity": 0, "suggestion": "No answer key available", "skipped": False}
    
    # RapidFuzz similarity (full text)
    fuzzy_score = fuzz.ratio(student_answer.lower(), expected_answer.lower())
    
    # Keyword match score
    keyword_score, matched, missing = keyword_match_score(student_answer, expected_answer)
    
    # Combined: 60% keyword + 40% fuzzy
    combined_score = (keyword_score * 0.6) + (fuzzy_score * 0.4)
    
    # Word count check
    student_words = len(student_answer.split())
    expected_words = len(expected_answer.split())
    is_longer = student_words > expected_words * 1.5
    
    # Boost if student wrote more and keywords match well
    if is_longer and keyword_score > 70:
        combined_score = min(combined_score + 10, 100)
    
    # Get section info
    max_marks = get_max_marks_for_question(question_no)
    section = get_section_name(question_no)
    
    # Proportional, continuous mark calculation
    suggested_marks = int(round((combined_score / 100.0) * max_marks))
    suggested_marks = max(0, min(suggested_marks, max_marks))
    
    # Generate suggestion
    if combined_score >= 80:
        suggestion = f"Excellent. Suggested marks: {suggested_marks} (Section {section} max: {max_marks})."
    elif combined_score >= 60:
        suggestion = f"Good. Suggested marks: {suggested_marks} (Section {section} max: {max_marks})."
    elif combined_score >= 40:
        suggestion = f"Average. Suggested marks: {suggested_marks} (Section {section} max: {max_marks})."
    else:
        suggestion = f"Poor. Suggested marks: {suggested_marks} (Section {section} max: {max_marks})."
    
    if is_longer and combined_score >= 60:
        suggestion += f" Student wrote {student_words} words, expected {expected_words} words. Comprehensive answer."
    
    if matched:
        suggestion += f" Keywords matched: {', '.join(list(matched)[:3])}."
    if missing:
        suggestion += f" Missing keywords: {', '.join(list(missing)[:3])}."

    return {
        "similarity": round(combined_score, 2),
        "fuzzy_score": round(fuzzy_score, 2),
        "keyword_score": round(keyword_score, 2),
        "matched_keywords": list(matched)[:5],
        "missing_keywords": list(missing)[:5],
        "suggestion": suggestion,
        "suggested_marks": suggested_marks,
        "max_marks": max_marks,
        "section": section,
        "skipped": False,
        "is_longer": is_longer,
        "student_word_count": student_words,
        "expected_word_count": expected_words
    }



# ============================================
# CHECK SPECIFIC QUESTION
# ============================================

def check_question(question_no):
    """Check a specific question against answer key"""
    
    # Get student answer from session
    questions = session.get("parsed_questions", [])
    student_answer = ""
    
    for q in questions:
        if q.get("question_no") == question_no:
            student_answer = q.get("answer", "")
            break
    
    if not student_answer:
        return {
            "error": True,
            "message": f"No answer found for question {question_no}",
            "skipped": True
        }
    
    # Get answer key
    answer_key = session.get("answer_key", {})
    expected_answer = answer_key.get(question_no, "")
    
    if not expected_answer:
        return {
            "error": True,
            "message": f"No answer key found for question {question_no}",
            "skipped": False
        }
    
    # ============================================
    # FIX: Use new compare_answer with question_no
    # ============================================
    
    result = compare_answer(student_answer, expected_answer, question_no)
    
    # Evidence already contains everything from compare_answer
    evidence = {
        "question_no": question_no,
        "expected_answer": result.get("expected_answer", expected_answer),
        "student_answer": result.get("student_answer", student_answer),
        "similarity": result.get("similarity", 0),
        "suggestion": result.get("suggestion", ""),
        "suggested_marks": result.get("suggested_marks", 0),
        "max_marks": result.get("max_marks", 0),
        "section": result.get("section", ""),
        "skipped": result.get("skipped", False),
        "matched_keywords": result.get("matched_keywords", []),
        "missing_keywords": result.get("missing_keywords", [])
    }
    
    # Store in session for revaluation
    session["last_answer_check"] = evidence
    
    return evidence

# ============================================
# GET ATTENDED QUESTIONS (From marks - for compatibility)
# ============================================

def get_attended_questions():
    """Get list of attended questions (from marks)"""
    return sorted(session.get("question_marks", {}).keys())


def get_unattended_questions():
    """Get list of unattended questions"""
    attended = get_attended_questions()
    parsed = session.get("parsed_questions", [])
    all_q = [q.get("question_no") for q in parsed if q.get("question_no")]
    return sorted([q for q in all_q if q not in attended])


# ============================================
# GET SECTION BREAKDOWN - DYNAMIC
# ============================================

def get_section_breakdown():
    """Get section-wise breakdown - uses config for max values"""
    marks = session.get("question_marks", {})
    subject = session.get("subject", "")
    config = get_subject_config(subject)
    
    section_a_max = config.get("section_a_max", 15)
    section_b_max = config.get("section_b_max", 25)
    section_c_max = config.get("section_c_max", 20)
    
    sections = {
        "A": {"attended": [], "marks": [], "total": 0, "count": 0, "max": section_a_max},
        "B": {"attended": [], "marks": [], "total": 0, "count": 0, "max": section_b_max},
        "C": {"attended": [], "marks": [], "total": 0, "count": 0, "max": section_c_max}
    }
    
    for q_no, m in marks.items():
        if q_no.startswith("A"):
            sections["A"]["attended"].append(q_no)
            sections["A"]["marks"].append(m)
            sections["A"]["total"] += m
            sections["A"]["count"] += 1
        elif q_no.startswith("B"):
            sections["B"]["attended"].append(q_no)
            sections["B"]["marks"].append(m)
            sections["B"]["total"] += m
            sections["B"]["count"] += 1
        elif q_no.startswith("C"):
            sections["C"]["attended"].append(q_no)
            sections["C"]["marks"].append(m)
            sections["C"]["total"] += m
            sections["C"]["count"] += 1
    
    return sections


# ============================================
# GET ATTENDED SUMMARY (Using answer text)
# ============================================

def get_attended_summary():
    """
    Get summary of attended vs total questions
    Uses answer text, not marks
    """
    attended, unattended = get_attended_from_answers()
    parsed_questions = session.get("parsed_questions", [])
    
    total_count = len(parsed_questions)
    attended_count = len(attended)
    percentage = round((attended_count / total_count) * 100, 2) if total_count > 0 else 0
    
    return {
        "attended_count": attended_count,
        "total_count": total_count,
        "attended_list": attended,
        "unattended_list": unattended,
        "percentage": percentage
    }


# ============================================
# DYNAMIC SECTION MARKS
# ============================================

def get_section_marks_by_config(section, question_marks):
    """Get section marks using config"""
    subject = session.get("subject", "")
    config = get_subject_config(subject)
    
    max_keys = {
        "A": "section_a_max",
        "B": "section_b_max",
        "C": "section_c_max"
    }
    
    max_value = config.get(max_keys.get(section, "section_a_max"), 15)
    
    total = 0
    count = 0
    for q_no, m in question_marks.items():
        if q_no.startswith(section):
            total += m
            count += 1
    
    return {
        "total": total,
        "count": count,
        "max": max_value
    }
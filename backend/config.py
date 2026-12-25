import os

# ============================================
# API SERVER CONFIGURATION
# ============================================

API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8000"))

# ============================================
# DYNAMIC PATH DETECTION
# ============================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ANSWER_KEY_DIR = os.path.join(BASE_DIR, "data", "answer_keys")
ANSWER_SHEET_DIR = os.path.join(BASE_DIR, "data", "answer_sheets")
OUTPUTS_DIR = os.path.join(BASE_DIR, "data", "outputs")
# ============================================
# SUBJECT CONFIGURATION
# ============================================

SUBJECT_CONFIG = {
    "DATA STRUCTURES": {
        "answer_key_file": "data_structures_answer_key.txt",
        "section_a_max": 15,
        "section_b_max": 25,
        "section_c_max": 20,
        "total_max": 60,
        "section_a_count": 7,
        "section_b_count": 7,
        "section_c_count": 3,
        "best_a": 5,
        "best_b": 5,
        "best_c": 2,
        "per_question_a": 3,
        "per_question_b": 5,
        "per_question_c": 10
    },
    "SOFTWARE ENGINEERING": {
        "answer_key_file": "software_engineering_answer_key.txt",
        "section_a_max": 15,
        "section_b_max": 25,
        "section_c_max": 20,
        "total_max": 60,
        "section_a_count": 7,
        "section_b_count": 7,
        "section_c_count": 3,
        "best_a": 5,
        "best_b": 5,
        "best_c": 2,
        "per_question_a": 3,
        "per_question_b": 5,
        "per_question_c": 10
    },
    "COMPUTER NETWORKS": {
        "answer_key_file": "computer_networks_answer_key.txt",
        "section_a_max": 15,
        "section_b_max": 25,
        "section_c_max": 20,
        "total_max": 60,
        "section_a_count": 7,
        "section_b_count": 7,
        "section_c_count": 3,
        "best_a": 5,
        "best_b": 5,
        "best_c": 2,
        "per_question_a": 3,
        "per_question_b": 5,
        "per_question_c": 10
    }
}

# ============================================
# DEFAULT CONFIGURATION
# ============================================

DEFAULT_CONFIG = {
    "answer_key_file": "default_answer_key.txt",
    "section_a_max": 15,
    "section_b_max": 25,
    "section_c_max": 20,
    "total_max": 60,
    "section_a_count": 7,
    "section_b_count": 7,
    "section_c_count": 3,
    "best_a": 5,
    "best_b": 5,
    "best_c": 2,
    "per_question_a": 3,
    "per_question_b": 5,
    "per_question_c": 10
}

# ============================================
# HELPER FUNCTIONS
# ============================================

def get_subject_config(subject):
    """Get configuration for a subject"""
    subject_upper = subject.upper()
    return SUBJECT_CONFIG.get(subject_upper, DEFAULT_CONFIG)


def get_section_config(section, subject):
    """Get configuration for a specific section"""
    config = get_subject_config(subject)
    
    section_mapping = {
        "A": {
            "max": config.get("section_a_max", 15),
            "count": config.get("section_a_count", 7),
            "best": config.get("best_a", 5),
            "per_question": config.get("per_question_a", 3),
            "prefix": "A"
        },
        "B": {
            "max": config.get("section_b_max", 25),
            "count": config.get("section_b_count", 7),
            "best": config.get("best_b", 5),
            "per_question": config.get("per_question_b", 5),
            "prefix": "B"
        },
        "C": {
            "max": config.get("section_c_max", 20),
            "count": config.get("section_c_count", 3),
            "best": config.get("best_c", 2),
            "per_question": config.get("per_question_c", 10),
            "prefix": "C"
        }
    }
    
    return section_mapping.get(section, section_mapping["A"])
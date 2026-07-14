# scripts/create_tables.py
import sys
import os
import sqlite3

# ============================================
# FIX: Add project root to Python path
# ============================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)


def create_tables():
    """Create all tables if they don't exist"""
    
    db_path = os.path.join(BASE_DIR, "data", "blind_evaluator.db")
    
    # Ensure data directory exists
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print(" CREATING DATABASE TABLES")
    print("="*60)
    
    # Create students table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT,
            register_number TEXT UNIQUE,
            subject TEXT
        )
    """)
    print(" students table created/verified")
    
    # Create evaluations table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS evaluations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            register_number TEXT,
            question_no TEXT,
            section TEXT,
            marks INTEGER
        )
    """)
    print(" evaluations table created/verified")
    
    # Create sessions table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            register_number TEXT,
            current_question INTEGER,
            total_marks INTEGER
        )
    """)
    print(" sessions table created/verified")
    
    # Create final_results table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS final_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            register_number TEXT UNIQUE,
            total_marks INTEGER,
            percentage INTEGER,
            grade TEXT,
            section_a INTEGER,
            section_b INTEGER,
            section_c INTEGER,
            evaluated_at TEXT
        )
    """)
    print(" final_results table created/verified")
    
    # Create revaluation_audit table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS revaluation_audit (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            register_number TEXT,
            question_no TEXT,
            old_marks INTEGER,
            new_marks INTEGER,
            reason TEXT,
            similarity INTEGER,
            timestamp TEXT
        )
    """)
    print(" revaluation_audit table created/verified")
    
    conn.commit()
    conn.close()
    
    print("\n" + "="*60)
    print(" ALL TABLES CREATED SUCCESSFULLY")
    print("="*60)


if __name__ == "__main__":
    create_tables()
# scripts/check_db.py
import sys
import os
import sqlite3

# ============================================
# FIX: Add project root to Python path
# ============================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

# Now you can import from backend if needed
# from backend.db.database import SessionLocal
# from backend.db.models import RevaluationAudit


def check_database():
    """Check database content"""
    
    # Database path
    db_path = os.path.join(BASE_DIR, "data", "blind_evaluator.db")
    
    if not os.path.exists(db_path):
        print(f" Database not found at: {db_path}")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print(" DATABASE VERIFICATION")
    print("="*60)
    
    # 1. Show all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    
    print("\n Tables in database:")
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
        count = cursor.fetchone()[0]
        print(f"  - {table[0]}: {count} records")
    
    # 2. Check revaluation_audit
    try:
        cursor.execute("SELECT COUNT(*) FROM revaluation_audit")
        count = cursor.fetchone()[0]
        print(f"\n Revaluation records: {count}")
        
        if count > 0:
            print("\n Latest 5 revaluation records:")
            print("-"*70)
            print(f"{'ID':<4} {'Register':<15} {'Question':<10} {'Old':<6} {'New':<6} {'Similarity':<10} {'Date':<20}")
            print("-"*70)
            
            cursor.execute("""
                SELECT id, register_number, question_no, old_marks, new_marks, similarity, timestamp
                FROM revaluation_audit
                ORDER BY timestamp DESC
                LIMIT 5
            """)
            
            for record in cursor.fetchall():
                sim = str(record[5]) if record[5] else "N/A"
                date = record[6][:19] if record[6] else "N/A"
                print(f"{record[0]:<4} {record[1]:<15} {record[2]:<10} {record[3]:<6} {record[4]:<6} {sim:<10} {date}")
            
            print("-"*70)
        else:
            print(" No revaluation records found.")
    
    except sqlite3.OperationalError:
        print(" revaluation_audit table doesn't exist yet!")
    
    # 3. Check students
    print("\n👤 STUDENTS")
    print("="*60)
    
    try:
        cursor.execute("SELECT register_number, student_name, subject FROM students")
        students = cursor.fetchall()
        if students:
            for s in students:
                print(f"  {s[0]}: {s[1]} ({s[2]})")
        else:
            print("  No students found")
    except sqlite3.OperationalError:
        print("  No students table found")
    
    # 4. Check final results
    print("\n FINAL RESULTS")
    print("="*60)
    
    try:
        cursor.execute("SELECT register_number, total_marks, percentage, grade FROM final_results")
        results = cursor.fetchall()
        if results:
            for r in results:
                print(f"  {r[0]}: {r[1]}/60 ({r[2]}%) - Grade: {r[3]}")
        else:
            print("  No final results found")
    except sqlite3.OperationalError:
        print("  No final_results table found")
    
    conn.close()
    
    print("\n" + "="*60)
    print("DATABASE CHECK COMPLETE")
    print("="*60)


if __name__ == "__main__":
    check_database()
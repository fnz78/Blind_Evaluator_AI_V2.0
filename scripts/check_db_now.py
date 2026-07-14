# scripts/check_db_now.py
import sys
import os
import sqlite3

# ============================================
# FIX: Add project root to Python path
# ============================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)


def check_database():
    """Check database content"""
    
    # Database path (always use data folder)
    db_path = os.path.join(BASE_DIR, "data", "blind_evaluator.db")
    
    if not os.path.exists(db_path):
        print(f"❌ Database not found at: {db_path}")
        
        # Check root as fallback
        root_db = os.path.join(BASE_DIR, "blind_evaluator.db")
        if os.path.exists(root_db):
            print(f"⚠️ Found database at root: {root_db}")
            db_path = root_db
        else:
            return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print("📊 DATABASE CONTENT")
    print("="*60)
    
    # 1. Show all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    
    print("\n📋 Tables:")
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
        count = cursor.fetchone()[0]
        print(f"  - {table[0]}: {count} records")
    
    # 2. Check revaluation_audit
    print("\n" + "="*60)
    print("📊 REVALUATION AUDIT")
    print("="*60)
    
    try:
        cursor.execute("SELECT COUNT(*) FROM revaluation_audit")
        count = cursor.fetchone()[0]
        print(f"Total revaluation records: {count}")
        
        if count > 0:
            cursor.execute("""
                SELECT register_number, question_no, old_marks, new_marks, 
                       similarity, timestamp
                FROM revaluation_audit
                ORDER BY timestamp DESC
                LIMIT 5
            """)
            
            print("\nLatest revaluations:")
            for r in cursor.fetchall():
                sim = str(r[4]) if r[4] else "N/A"
                date = r[5][:19] if r[5] else "N/A"
                print(f"  {r[0]}: {r[1]} {r[2]}→{r[3]} marks ({sim}%) at {date}")
    
    except sqlite3.OperationalError:
        print("❌ revaluation_audit table doesn't exist yet")
    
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
    print("\n📊 FINAL RESULTS")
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
    print("✅ DATABASE CHECK COMPLETE")
    print("="*60)


if __name__ == "__main__":
    check_database()
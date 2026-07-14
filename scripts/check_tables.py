# scripts/check_tables.py
import sys
import os
import sqlite3

# ============================================
# FIX: Add project root to Python path
# ============================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)


def check_tables():
    """Check all tables in database"""
    
    db_path = os.path.join(BASE_DIR, "data", "blind_evaluator.db")
    
    if not os.path.exists(db_path):
        print(f" Database not found at: {db_path}")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print(" DATABASE TABLES")
    print("="*60)
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = cursor.fetchall()
    
    if not tables:
        print(" No tables found!")
        return
    
    print(f"\n Found {len(tables)} tables:\n")
    
    for table in tables:
        table_name = table[0]
        
        # Get column info
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        
        # Get row count
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        
        print(f" {table_name} ({count} records)")
        print("   Columns:")
        for col in columns:
            print(f"     - {col[1]} ({col[2]})")
        print()
    
    conn.close()


if __name__ == "__main__":
    check_tables()
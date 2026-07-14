# scripts/find_db.py
import sys
import os
import glob

# ============================================
# FIX: Add project root to Python path
# ============================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)


def find_database():
    """Find database file locations"""
    
    print("\n" + "="*60)
    print(" SEARCHING FOR DATABASE")
    print("="*60)
    
    # Search patterns
    patterns = [
        "*.db",
        "*.sqlite",
        "*.sqlite3"
    ]
    
    found_files = []
    
    for pattern in patterns:
        # Search in project root
        for file in glob.glob(os.path.join(BASE_DIR, pattern)):
            found_files.append(file)
        # Search in data folder
        for file in glob.glob(os.path.join(BASE_DIR, "data", pattern)):
            found_files.append(file)
        # Search recursively
        for file in glob.glob(os.path.join(BASE_DIR, "**", pattern), recursive=True):
            if file not in found_files:
                found_files.append(file)
    
    if found_files:
        print(f"\n Found {len(found_files)} database files:\n")
        for file in found_files:
            size = os.path.getsize(file) / 1024
            rel_path = os.path.relpath(file, BASE_DIR)
            print(f"   {rel_path} ({size:.1f} KB)")
    else:
        print("\n No database files found!")
    
    print("\n" + "="*60)


if __name__ == "__main__":
    find_database()
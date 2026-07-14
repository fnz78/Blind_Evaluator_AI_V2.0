"""
Path utilities for finding project root
"""

import os
import sys

def get_project_root():
    """Find the project root directory"""
    
    # Start from current file's directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Go up until we find 'backend' folder or 'data' folder
    while current_dir:
        # Check if this is the project root
        if os.path.exists(os.path.join(current_dir, 'data', 'answer_keys')):
            return current_dir
        
        # Go up one level
        parent = os.path.dirname(current_dir)
        if parent == current_dir:  # Reached root
            break
        current_dir = parent
    
    # Fallback: Use current working directory
    return os.getcwd()

# Project root
PROJECT_ROOT = get_project_root()

# Paths
ANSWER_KEY_DIR = os.path.join(PROJECT_ROOT, "data", "answer_keys")
ANSWER_SHEET_DIR = os.path.join(PROJECT_ROOT, "data", "answer_sheets")
OUTPUTS_DIR = os.path.join(PROJECT_ROOT, "data", "outputs")
"""
file_indexer.py — Numbered File Menu Builder
------------------------------------------------------------------------------
Purpose: Converts the scanned file paths into a 1-based dictionary
         (`{1: {"name": "student1", "path": "..."}, ...}`) so teachers can say
         "open file 1" by number and hear friendly spoken names.

Used by:
  - `backend/api/routes.py`          (`GET /api/files`)
  - `backend/voice/action_engine.py` (`scan_files`, `open_file`, `open_latest_file`)
"""

from pathlib import Path

from backend.file_engine.file_discovery import (
    scan_files
)


def build_file_index():
    """Scan answer sheets and return a 1-based index mapping numbers to name + path."""

    files = scan_files()

    indexed_files = {}

    counter = 1

    for file_path in files:

        file_name = Path(file_path).stem

        friendly_name = (

            file_name
            .replace("_", " ")
            .replace("-", " ")
        )

        indexed_files[counter] = {

            "name": friendly_name,
            "path": file_path
        }

        counter += 1

    return indexed_files
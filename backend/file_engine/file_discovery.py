"""
file_discovery.py — Answer Sheet Folder Scanner
------------------------------------------------------------------------------
Purpose: Scans `data/answer_sheets/` (from `backend/config.py`) for supported
         student answer sheet files (.txt, .pdf, .docx) and finds the newest one.

Used by:
  - `backend/api/routes.py`          (`GET /api/files`)
  - `backend/file_engine/file_indexer.py`
  - `backend/voice/action_engine.py` (`open_latest_file` voice intent)
"""

from pathlib import Path
from backend.config import ANSWER_SHEET_DIR
# Use config path
BASE_FOLDER = ANSWER_SHEET_DIR


SUPPORTED_FILES = [

    ".txt",
    ".pdf",
    ".docx"

]
def scan_files():
    """Return a list of full paths for all supported files in `ANSWER_SHEET_DIR`."""
    files = []
    folder = Path(ANSWER_SHEET_DIR)

    if not folder.exists():

        return []

    for file in folder.iterdir():

        if file.suffix.lower() in SUPPORTED_FILES:

            files.append(str(file))

    return files


def get_latest_file():
    """Return the path of the most recently modified answer sheet, or None if empty."""

    files = scan_files()

    if not files:

        return None

    latest = max(

        files,

        key=lambda x: Path(x).stat().st_mtime

    )

    return latest
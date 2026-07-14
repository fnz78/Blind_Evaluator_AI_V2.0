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
    files = []
    folder = Path(ANSWER_SHEET_DIR)

    if not folder.exists():

        return []

    for file in folder.iterdir():

        if file.suffix.lower() in SUPPORTED_FILES:

            files.append(str(file))

    return files


def get_latest_file():

    files = scan_files()

    if not files:

        return None

    latest = max(

        files,

        key=lambda x: Path(x).stat().st_mtime

    )

    return latest
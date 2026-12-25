"""
document_reader.py — Answer Sheet Text Extractor (.txt / .docx / .pdf)
------------------------------------------------------------------------------
Purpose: Reads raw text from a student answer sheet file regardless of format
         and normalizes whitespace/separators using `clean_text()`.

Used by:
  - `backend/api/routes.py`         (`POST /api/files/open`)
  - `backend/voice/action_engine.py` (`read_file` voice intent)
"""

from pathlib import Path

import fitz

from docx import Document

from backend.file_engine.text_cleaner import (
    clean_text
)


def read_txt(file_path):
    """Read a UTF-8 plain text file and return cleaned text."""

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:

        text = file.read()

    return clean_text(text)


def read_docx(file_path):
    """Extract paragraph text from a Word (.docx) file and return cleaned text."""

    doc = Document(file_path)

    full_text = []

    for para in doc.paragraphs:

        full_text.append(para.text)

    return clean_text(
        "\n".join(full_text)
    )


def read_pdf(file_path):
    """Extract text from every page of a PDF using PyMuPDF (fitz) and clean it."""

    doc = fitz.open(file_path)

    text = ""

    for page in doc:

        text += page.get_text()

    return clean_text(text)


def read_document(file_path):
    """Pick the right reader based on file extension (.txt, .docx, .pdf); None if unsupported."""

    suffix = Path(file_path).suffix.lower()

    if suffix == ".txt":

        return read_txt(file_path)

    elif suffix == ".docx":

        return read_docx(file_path)

    elif suffix == ".pdf":

        return read_pdf(file_path)

    else:

        return None
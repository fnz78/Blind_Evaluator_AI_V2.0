"""
text_cleaner.py — Extracted Text Normalizer
------------------------------------------------------------------------------
Purpose: Cleans raw text extracted from PDF, DOCX, or TXT answer sheets by
         collapsing repeated whitespace/newlines and stripping `===` divider
         lines so question/answer parsers receive clean text.

Used by:
  - `backend/file_engine/document_reader.py` (called on every read file)
"""

import re


def clean_text(text):
    """Collapse extra whitespace and remove repeated `=` divider characters."""

    # Collapse tabs, newlines, and multiple spaces into single spaces
    text = re.sub(
        r"\s+",
        " ",
        text
    )
    
    # Remove decorative `===` section separator lines
    text=re.sub(
        r"=+",
        " ",
        text
    )

    # Collapse any extra spaces introduced by removing separators
    text=re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()
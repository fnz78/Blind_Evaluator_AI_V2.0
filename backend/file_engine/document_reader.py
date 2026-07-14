from pathlib import Path

import fitz

from docx import Document

from backend.file_engine.text_cleaner import (
    clean_text
)


def read_txt(file_path):

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:

        text = file.read()

    return clean_text(text)


def read_docx(file_path):

    doc = Document(file_path)

    full_text = []

    for para in doc.paragraphs:

        full_text.append(para.text)

    return clean_text(
        "\n".join(full_text)
    )


def read_pdf(file_path):

    doc = fitz.open(file_path)

    text = ""

    for page in doc:

        text += page.get_text()

    return clean_text(text)


def read_document(file_path):

    suffix = Path(file_path).suffix.lower()

    if suffix == ".txt":

        return read_txt(file_path)

    elif suffix == ".docx":

        return read_docx(file_path)

    elif suffix == ".pdf":

        return read_pdf(file_path)

    else:

        return None
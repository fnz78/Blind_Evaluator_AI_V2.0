# tests/test_pdf.py
import os
import pytest
import fitz

def test_pdf_extraction():
    """Verify that PyMuPDF (fitz) can open the sample PDF file and extract text"""
    pdf_path = os.path.join(os.path.dirname(__file__), "sample.pdf")
    assert os.path.exists(pdf_path)
    
    doc = fitz.open(pdf_path)
    assert len(doc) > 0
    page = doc[0]
    text = page.get_text()
    # verify that the text is extracted
    assert isinstance(text, str)
    doc.close()

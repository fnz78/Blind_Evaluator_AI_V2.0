# tests/test_number_extraction.py
import pytest
from backend.voice.intent_engine import extract_number

def test_number_words_extraction():
    """Test that number words are correctly mapped to integer digits"""
    assert extract_number("one") == 1
    assert extract_number("five") == 5
    assert extract_number("ten") == 10
    assert extract_number("eleven") == 11
    assert extract_number("sixteen") == 16
    assert extract_number("twenty") == 20
    assert extract_number("unknown") == 0
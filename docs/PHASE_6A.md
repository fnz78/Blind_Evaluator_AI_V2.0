# Phase 6A — Answer Extraction

## Purpose

Extract student answers separately from question text and store them inside the parser output.

## Files Modified

- `backend/parser/question_parser.py`

## Input

```
Question A1:
What is a Stack?

Answer:
A stack is a linear data structure...
```

## Output Structure

```json
{
    "question_no": "A1",
    "section": "A",
    "question": "What is a Stack?",
    "answer": "A stack is a linear data structure..."
}
```

## Features Implemented

- Question extraction
- Answer extraction
- Section detection
- Question numbering support
- Compatibility with Phase 5B session recovery

## Testing Performed

- A1–A7 answers extracted
- B1–B6 answers extracted
- C1–C3 answers extracted
- Long answers verified
- Parser output verified

## Result

Phase 6A completed successfully.
System now stores full student answers.

## Current Status

- Phase 1  ✅
- Phase 2  ✅
- Phase 2.5 ✅
- Phase 2.6 ✅
- Phase 3  ✅
- Phase 4  ✅
- Phase 5A ✅
- Phase 5B ✅
- Phase 6A ✅
- Phase 6B ⏭ Next

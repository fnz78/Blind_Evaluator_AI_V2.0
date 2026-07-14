# Phase 3 README - File Discovery + Document Reading Engine

## Overview

Phase 3 transforms the Blind Evaluator AI from a basic voice assistant into a document-aware evaluation prototype capable of:

- Discovering local files
- Opening student answer sheets
- Reading TXT, DOCX, and PDF files
- Voice-controlled file access
- Session-based document handling
- Accessibility-focused document reading

This phase introduces the foundation required for intelligent answer evaluation in upcoming phases.

## Phase 3 Objectives

The main goal of Phase 3 was to allow a blind teacher to:

- Access files using only voice commands
- Read answer sheets without keyboard or mouse interaction
- Open the latest file automatically
- Open a specific file by voice
- Store active document state
- Prepare the system for question-wise navigation in Phase 4

## Features Implemented

### File Discovery System

The system can now:

- Scan folders for supported files
- Detect TXT, DOCX, and PDF documents
- Build indexed file lists
- Store available files in session memory

### Voice-Based File Access

Implemented commands:

- scan files
- open latest file
- open file
- read file
- close file

The blind teacher can now interact with files entirely through voice commands.

### Document Reading Engine

Implemented support for:

| File Type | Status    |
| --------- | --------- |
| TXT       | Supported |
| DOCX      | Supported |
| PDF       | Supported |

The system extracts text content and prepares it for accessibility-friendly speech output.

### Session State Improvements

Phase 3 introduced:

- `current_file` tracking
- `document_text` storage
- `available_files` indexing
- `parsed_questions` preparation
- active document session handling

## Folder Structure

```
blind-evaluator/
│
├── backend/
│   │
│   ├── voice/
│   │   ├── local_voice_assistant.py
│   │   ├── intent_engine.py
│   │   ├── action_engine.py
│   │   ├── command_aliases.py
│   │   ├── fuzzy_matcher.py
│   │   ├── session_state.py
│   │   └── marks_parser.py
│   │
│   ├── file_engine/
│   │   ├── file_discovery.py
│   │   ├── document_reader.py
│   │   ├── file_indexer.py
│   │   └── text_cleaner.py
│   │
│   └── parser/
│       └── question_parser.py
│
├── data/
│   └── answer_sheets/
│
├── tests/
│
├── requirements.txt
│
└── README.md
```

## Supported File Types

Phase 3 supports:

- `.txt`
- `.docx`
- `.pdf`

## Voice Commands Implemented

| Command          | Purpose                              |
| ---------------- | ------------------------------------ |
| scan files       | Detect available documents           |
| open latest file | Open newest uploaded file            |
| open file        | Open indexed file                    |
| read file        | Read current document                |
| close file       | Close active document                |
| next             | Move to next question (future-ready) |
| previous         | Move to previous question            |
| repeat           | Repeat current content               |
| give marks       | Assign marks                         |
| add marks        | Increase marks                       |
| reduce marks     | Reduce marks                         |
| show marks       | Read current marks                   |
| show total marks | Read total marks                     |
| help             | List commands                        |
| stop             | Stop assistant                       |

## Accessibility Improvements

Phase 3 introduced several accessibility-focused upgrades:

### Blind-Friendly Voice Workflow

The teacher can:

- interact completely through speech
- access files hands-free
- receive spoken confirmations
- operate without visual navigation

### Text Cleaning

The system removes noisy formatting such as:

```
==========
----------
```

This improves speech clarity for blind users.

### Continuous Voice Interaction

The assistant now supports:

- continuous listening
- repeated command handling
- spoken feedback loop

## Testing Completed

Phase 3 was tested using:

- **TXT Files**: successful reading, question detection preparation
- **DOCX Files**: paragraph extraction verified
- **PDF Files**: multi-page reading verified
- **Voice Commands**: scan files, open latest file, open file, read file, close file, help, stop

## Known Limitations in Phase 3

The following limitations were intentionally identified for future phases:

### Full Document Reading

Currently the system reads:

- large chunks of text
- not question-by-question navigation

This will be solved in Phase 4.

### No Intelligent Question Parsing Yet

Commands like:

- next
- previous
- repeat

cannot fully navigate questions until the parser is implemented.

### Fuzzy Matching Limitations

Some voice commands may:

- fail recognition
- mis-detect due to speech variations
- require repeated attempts

This will improve in future contextual intent phases.

## Major Learnings from Phase 3

Phase 3 revealed critical accessibility insights:

Blind users should not hear full documents continuously

Instead:

- content must be chunked
- question-wise navigation is necessary
- section-wise reading is essential

This discovery directly shaped the architecture of Phase 4.

## Architecture Progress

By completing Phase 3, the project now contains:

- Voice Infrastructure
- Intent Recognition
- Marks Engine
- File Discovery
- Document Reading
- Accessibility Voice Flow

The system is now ready for intelligent parsing and evaluation navigation.

## Next Phase

**Phase 4 — Question Parser + Intelligent Navigation**

Upcoming features:

- Question extraction
- Section detection
- Question-wise navigation
- Repeat current question
- Go to specific question
- Optional question detection
- Section rule parsing
- Accessibility chunk reading
- Smart evaluation flow

## Current Project Status

| Phase     | Status     |
| --------- | ---------- |
| Phase 1   | Completed  |
| Phase 2   | Completed  |
| Phase 2.5 | Completed  |
| Phase 2.6 | Completed  |
| Phase 3   | Completed  |
| Phase 4   | Next Phase |

## Final Result of Phase 3

The Blind Evaluator AI can now:

- detect answer sheet files
- open files using voice
- read TXT, DOCX, and PDF documents
- maintain evaluation session state
- provide spoken accessibility feedback
- prepare documents for intelligent evaluation parsing

Phase 3 established the first working blind-accessible evaluation prototype foundation.

## Code Implementation for Phase 3

### `backend/file_engine/file_discovery.py`

```python
from pathlib import Path


SUPPORTED_FILES = [

    ".txt",
    ".pdf",
    ".docx"

]

BASE_FOLDER = "data/answer_sheets"


def scan_files():

    files = []

    folder = Path(BASE_FOLDER)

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
```

### `backend/file_engine/document_reader.py`

```python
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
```

### `backend/file_engine/file_indexer.py`

```python
from pathlib import Path

from backend.file_engine.file_discovery import (
    scan_files
)


def build_file_index():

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
```

### `backend/file_engine/text_cleaner.py`

```python
import re


def clean_text(text):

    text = re.sub(
        r"\s+",
        " ",
        text
    )
    #REMOVE MULLTIPPLE DASHES
    text=re.sub(
        r"=+",
        " ",
        text
    )
    #REMOVE EXTRA SPACES
    text=re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()
```

### `backend/parser/question_parser.py`

```python
import re


def parse_questions(text):

    questions = []

    pattern = r"Question\s+\d+:(.*?)(?=Question\s+\d+:|End of Answer Sheet|$)"

    matches = re.findall(

        pattern,
        text,
        re.DOTALL | re.IGNORECASE

    )

    for match in matches:

        cleaned = match.strip()

        questions.append(cleaned)

    return questions
```

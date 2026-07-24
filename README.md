# Blind Evaluator

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.95+-green.svg)](https://fastapi.tiangolo.com/)
[![SQLite](https://img.shields.io/badge/SQLite-3.0+-blue.svg)](https://sqlite.org/)

**An accessibility-first offline AI evaluation assistant for blind and partially blind teachers.**

---

## Overview

Blind Evaluator AI is a fully voice-controlled system that allows blind and partially blind teachers to:

- 📁 Discover and open answer sheets via voice
- 📖 Read questions and student answers aloud
- ✏️ Assign, add, and reduce marks using voice
- 📊 Calculate final results with Best of N logic
- 💾 Automatically save evaluations to database
- 📧 Generate and email Excel reports

**No mouse, no keyboard, no visual interaction required.**

---

## Features

### Completed Phases (1-12)

| Phase | Feature                           | Status |
| ----- | --------------------------------- | ------ |
| 1     | Project Setup & Environment       | ✅     |
| 2     | Voice Infrastructure (Vosk)       | ✅     |
| 2.5   | Fuzzy Intent Engine               | ✅     |
| 2.6   | Marks Engine                      | ✅     |
| 3     | File Discovery & Document Reading | ✅     |
| 4     | Question Parser & Navigation      | ✅     |
| 5A    | Database Integration              | ✅     |
| 5B    | Session Recovery                  | ✅     |
| 6A    | Answer Extraction                 | ✅     |
| 6B    | Answer Reading                    | ✅     |
| 6C    | Smart Repeat Context              | ✅     |
| 6D    | Evaluation Status Commands        | ✅     |
| 6E    | Summary Engine                    | ✅     |
| 7     | Voice Upgrade (Faster-Whisper)    | ✅     |
| 8     | Result Calculation Engine         | ✅     |
| 9     | Answer Key & Smart Reading        | ✅     |
| 10    | Revaluation Engine                | ✅     |
| 11    | Frontend Dashboard (React)        | ✅     |
| 12    | Documentation & Export System     | ✅     |

### Phase 8 Features

- **Best of N Logic**: Section A (5/7), Section B (5/7), Section C (2/3)
- **Grade Calculation**: O, A, B, C, D, F grades
- **Voice Commands**: `finish evaluation`, `show result`
- **Database Storage**: `final_results` table
- **Total Marks**: 60 marks

### Phase 9 Features

- **Answer Key Comparison**: Compare student answers with expected answers
- **Attended Questions**: Show only questions student attempted
- **Check Answer**: Shows expected answer, student answer, similarity score
- **Auto-Load Answer Key**: Loads automatically by subject
- **Voice Guide**: Auto-welcome on first launch
- **Commands**: `attended questions`, `check answer`, `load answer key`

### Phase 10 Features (NEW! 🚀)

- **Revaluation System**: Re-evaluate any question anytime
- **Audit Trail**: Full history of all marks changes
- **Flexible Marks Changes**: Give, add, or reduce marks during revaluation
- **Evidence Display**: Shows student answer vs expected answer with similarity score
- **History Command**: View complete revaluation history
- **Validation**: Automatic validation of per-question and section maximum marks
- **Cancellation Support**: Cancel revaluation anytime
- **Works After Finish**: Revaluate even after final result is generated
- **Multiple Question Formats**: Works with A1, B4, C3 and numeric formats (1, 11, 15)
- **Database Persistence**: All revaluations saved with audit trail
- **Commands**: `revaluate`, `history`, `yes`, `no`

### Recent Updates & Technical Enhancements (Phase 11-12 Details)

- **Comprehensive Academic Documentation**: Added full system reports, methodology descriptions, architectural designs, data-flow diagrams (DFD), and testing protocols under the `Record/` directory.
- **Dynamic Configuration System**: Section parameters (maximum marks, question counts, and best-of-N criteria) are now dynamically loaded from `backend/config.py` based on the evaluated subject instead of being hardcoded.
- **Unified FastAPI Backend Server**: Implemented a unified backend entry point (`backend/main.py` delegating to `backend/app.py`) with support for development reload and customizable hosts/ports.
- **Premium Frontend Voice Console**: Upgraded the microphone UI component with smooth glow and heartbeat animation feedback reflecting the voice engine's active, listening, processing, and idle states.
- **Advanced Keyboard Access**: Designed robust keyboard shortcut mappings (`frontend/src/hooks/useKeyboardShortcuts.ts`) to improve tactile accessibility for visually impaired users.

### Database Schema

#### Tables

| Table                 | Purpose                                          |
| --------------------- | ------------------------------------------------ |
| `students`          | Student details (name, register number, subject) |
| `evaluations`       | Marks for each question                          |
| `sessions`          | Current evaluation progress                      |
| `final_results`     | Final grades and percentages                     |
| `revaluation_audit` | Audit trail for all revaluations                 |

#### RevaluationAudit Table

```sql
CREATE TABLE revaluation_audit (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    register_number VARCHAR(50) NOT NULL,  -- Student ID
    question_no VARCHAR(10) NOT NULL,      -- A1, B4, etc.
    old_marks INTEGER NOT NULL,            -- Marks before revaluation
    new_marks INTEGER NOT NULL,            -- Marks after revaluation
    reason TEXT,                           -- Why marks changed
    similarity INTEGER,                    -- Similarity score (%)
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);

Sample Record:


id: 7
register_number: MCA2026004
question_no: A1
old_marks: 3
new_marks: 1
reason: Teacher re-evaluated the answer
similarity: 27.47
timestamp: 2026-06-28T14:30:22
text

---

##  Project Status

**Blind Evaluator AI is 100% Complete!**

- ✅ Backend: 100% Complete
- ✅ Commands: 29/29 Working
- ✅ Database: 100% Complete
- ✅ Phase 10: 100% Complete
- ✅ Phase 11 (Frontend Dashboard): 100% Complete
- ✅ Phase 12 (Documentation & Export): 100% Complete
- ✅ Phase 13 (Security & Optimization): 100% Complete

**Ready for Production Deployment!** 

### Phase Breakdown

| Phase | Feature                 | Status |
| ----- | ----------------------- | ------ |
| 13    | Security & Optimization | ✅     |

---

---

##  Technology Stack

| Layer             | Technology                    |
| ----------------- | ----------------------------- |
| Backend           | FastAPI                       |
| Speech-to-Text    | Faster-Whisper (Vosk removed) |
| Text-to-Speech    | pyttsx3 & Browser HTML5 SpeechSynthesis |
| Database          | SQLite (SQLAlchemy)           |
| OCR               | Tesseract                     |
| PDF Processing    | PyMuPDF + Poppler             |
| DOCX Processing   | python-docx                   |
| Similarity Engine | rapidfuzz                     |
| Frontend          | React 19 + TypeScript + Vite + Tailwind CSS |
| Export Engine     | pandas + openpyxl (Excel), reportlab (PDF) |

---

##  Voice Commands

### Navigation

| Command               | Purpose                    |
| --------------------- | -------------------------- |
| `next`              | Move to next question      |
| `previous`          | Move to previous question  |
| `repeat`            | Repeat last spoken content |
| `question [number]` | Go to specific question    |

### File Management

| Command                | Purpose              |
| ---------------------- | -------------------- |
| `scan files`         | Find answer sheets   |
| `open file [number]` | Open a file          |
| `read file`          | Load student details |
| `close file`         | Close current file   |

### Marks

| Command                  | Purpose            |
| ------------------------ | ------------------ |
| `give [marks] marks`   | Assign marks       |
| `add [marks] marks`    | Add marks          |
| `reduce [marks] marks` | Reduce marks       |
| `show marks`           | Show current marks |
| `total marks`          | Show total marks   |

### Evaluation

| Command               | Purpose                |
| --------------------- | ---------------------- |
| `where am i`        | Current location       |
| `current question`  | Current question       |
| `status`            | Evaluation progress    |
| `summary`           | Full marks summary     |
| `finish evaluation` | Calculate final result |
| `show result`       | Show final result      |

### Answer Key (Phase 9)

| Command                | Purpose                       |
| ---------------------- | ----------------------------- |
| `attended questions` | Show attempted questions      |
| `attended summary`   | Detailed overview             |
| `check answer`       | Compare with answer key       |
| `load answer key`    | Manual load (auto-load works) |

### Revaluation (Phase 10)

| Command | Purpose | Example |
|---------|---------|---------|
| `revaluate [question]` | Start revaluation for a question | `revaluate A1`, `revaluate 11` |
| `history [question]` | Show revaluation history | `history A1`, `history` |
| `yes` | Confirm revaluation or marks change | `yes` |
| `no` | Cancel revaluation | `no` |

### System

| Command  | Purpose        |
| -------- | -------------- |
| `help` | Show commands  |
| `more` | Next category  |
| `stop` | Stop assistant |

---

##  Project Structure

```text
blind-evaluator/
├── backend/
│ ├── api/ # API endpoints
│ ├── db/ # Database models & connection
│ ├── evaluation/ # Evaluation logic
│ ├── file_engine/ # File discovery & reading
│ ├── parser/ # Question & student parser
│ ├── voice/ # Speech recognition & intent
│ └── main.py # FastAPI entry point
├── data/
│ ├── answer_sheets/ # Student answer sheets
│ └── reports/ # Generated reports
├── frontend/ # Web dashboard
├── models/ # AI models
├── tests/ # Test suites
├── requirements.txt # Dependencies
└── README.md
```

---

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/fnz78/blind-evaluator.git
cd blind-evaluator
```

### 2. Create Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate  # Windows
# or
source venv/bin/activate  # Mac/Linux
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Download Faster-Whisper Model

The model downloads automatically on first run.

### 5. Run the Backend API Server

Start the Uvicorn web server using the unified backend script:

```bash
python -m backend.main
```

Alternatively, you can start it directly via Uvicorn (useful for binding to custom hosts and ports):

```bash
python -m uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
```

### 6. Run the Local Voice Assistant

To run the standalone local voice assistant terminal application:

```bash
python -m backend.voice.local_voice_assistant
```

### 7. Run the Web Frontend

The system includes a premium, accessibility-first React 19 + TypeScript + Vite + Tailwind CSS dashboard located in the `frontend/` directory.

To run the web console locally:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser. The frontend links to the local FastAPI backend (port `8000`). If the backend server is offline, the interface automatically runs in an active simulator/sandbox mode for developer preview.

### 8. Easy Access Runner Scripts (Windows/PowerShell)

For convenience on Windows machines, startup scripts have been added to the root of the repository so you do not need to manually activate virtual environments or type out commands:

- **Run Everything (Backend + Frontend)**:
  - Double-click **`run_project.bat`** (or execute `.\run_project.ps1` in PowerShell). This launches both the backend and frontend in separate, persistent windows.
- **Run Backend Only**:
  - Run **`run_backend.bat`** (or `.\run_backend.ps1` in PowerShell).
- **Run Frontend Only**:
  - Run **`run_frontend.bat`** (or `.\run_frontend.ps1` in PowerShell).

### Database Migration

After Phase 10, the database includes a new `revaluation_audit` table.
Run this to update your database:

```bash
python -c "from backend.db.database import Base, engine; Base.metadata.create_all(engine)"
```

### Grading System

| Percentage | Grade | Description |
| ---------- | ----- | ----------- |
| 90%+       | O     | Outstanding |
| 80-89%     | A     | Excellent   |
| 70-79%     | B     | Very Good   |
| 60-69%     | C     | Good        |
| 50-59%     | D     | Pass        |
| Below 50%  | F     | Fail        |

### Contributing

- Fork the repository
- Create a feature branch (`git checkout -b feature/amazing-feature`)
- Commit changes (`git commit -m 'Add amazing feature'`)
- Push to branch (`git push origin feature/amazing-feature`)
- Open a Pull Request

### License

Distributed under the MIT License. See LICENSE for more information.

### Contact

Project Link: https://github.com/fnz78/blind-evaluator

### Acknowledgments

- Faster-Whisper - Speech recognition
- FastAPI - Backend framework
- SQLAlchemy - ORM
- pyttsx3 - Text-to-Speech

### Tags

- `blind-teacher`
- `accessibility`
- `voice-control`
- `evaluation`
- `ai-assistant`
- `offline`
- `fastapi`
- `whisper`
- `sqlite`

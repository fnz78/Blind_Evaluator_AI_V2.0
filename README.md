# Blind Evaluator

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111+-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19-blue.svg)](https://reactjs.org/)
[![SQLite](https://img.shields.io/badge/SQLite-3.0+-blue.svg)](https://sqlite.org/)

**An accessibility-first offline AI evaluation assistant for blind and partially blind teachers.**

---

## 📋 Overview

Blind Evaluator AI is a fully voice-controlled system that allows blind and partially blind teachers to:

- 📁 Discover and open answer sheets via voice
- 📖 Read questions and student answers aloud
- ✏️ Assign, add, and reduce marks using voice
- 📊 Calculate final results with Best of N logic
- 💾 Automatically save evaluations to database
- 📄 Generate Excel and PDF reports
- 🔄 Revaluate any question with full audit trail

**No mouse, no keyboard, no visual interaction required.**

---

## 🎯 Features

### ✅ Completed Phases (1-13)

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
| 13    | Security & Optimization           | ✅     |

### Core Features

| Feature               | Description                                 |
| --------------------- | ------------------------------------------- |
| **Voice-First** | All interactions are voice-driven           |
| **Offline**     | No internet dependency                      |
| **Accessible**  | Designed for blind/partially blind teachers |
| **Best of N**   | Automatic section-wise calculation          |
| **Revaluation** | Full audit trail for marks changes          |
| **Export**      | Excel and PDF report generation             |
| **Frontend**    | React dashboard for sighted assistants      |

### Phase-specific Feature Breakdown

#### Phase 8: Result Engine

- **Best of N Logic**: Section A (5/7), Section B (5/7), Section C (2/3)
- **Grade Calculation**: O, A, B, C, D, F grades
- **Voice Commands**: `finish evaluation`, `show result`
- **Database Storage**: `final_results` table
- **Total Marks**: 60 marks

#### Phase 9: Answer Key & Smart Reading

- **Answer Key Comparison**: Compare student answers with expected answers
- **Attended Questions**: Show only questions student attempted
- **Check Answer**: Shows expected answer, student answer, similarity score
- **Auto-Load Answer Key**: Loads automatically by subject
- **Voice Guide**: Auto-welcome on first launch
- **Commands**: `attended questions`, `check answer`, `load answer key`

#### Phase 10: Revaluation Engine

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

#### Recent Updates & Technical Enhancements (Phase 11-12 Details)

- **Comprehensive Academic Documentation**: Added full system reports, methodology descriptions, architectural designs, data-flow diagrams (DFD), and testing protocols under the `Record/` directory.
- **Dynamic Configuration System**: Section parameters (maximum marks, question counts, and best-of-N criteria) are now dynamically loaded from `backend/config.py` based on the evaluated subject instead of being hardcoded.
- **Unified FastAPI Backend Server**: Implemented a unified backend entry point (`backend/main.py` delegating to `backend/app.py`) with support for development reload and customizable hosts/ports.
- **Premium Frontend Voice Console**: Upgraded the microphone UI component with smooth glow and heartbeat animation feedback reflecting the voice engine's active, listening, processing, and idle states.
- **Advanced Keyboard Access**: Designed robust keyboard shortcut mappings (`frontend/src/hooks/useKeyboardShortcuts.ts`) to improve tactile accessibility for visually impaired users.

---

## 🗄️ Database Schema

### Tables

| Table                 | Purpose                                          |
| --------------------- | ------------------------------------------------ |
| `students`          | Student details (name, register number, subject) |
| `evaluations`       | Marks for each question                          |
| `sessions`          | Current evaluation progress                      |
| `final_results`     | Final grades and percentages                     |
| `revaluation_audit` | Audit trail for all revaluations                 |

### RevaluationAudit Table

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
```

#### Sample Record:

```text
id: 7
register_number: MCA2026004
question_no: A1
old_marks: 3
new_marks: 1
reason: Teacher re-evaluated the answer
similarity: 27.47
timestamp: 2026-06-28T14:30:22
```

---

## 🎤 Voice Commands (29 Commands)

### Navigation

| Command                 | Purpose                    |
| ----------------------- | -------------------------- |
| `next`                | Move to next question      |
| `previous`            | Move to previous question  |
| `repeat`              | Repeat last spoken content |
| `question [A1/B1/C1]` | Go to specific question    |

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

### Answer Key

| Command                | Purpose                       |
| ---------------------- | ----------------------------- |
| `attended questions` | Show attempted questions      |
| `attended summary`   | Detailed overview             |
| `check answer`       | Compare with answer key       |
| `load answer key`    | Manual load (auto-load works) |

### Revaluation

| Command                  | Purpose                             | Example                            |
| ------------------------ | ----------------------------------- | ---------------------------------- |
| `revaluate <question>` | Start revaluation                   | `revaluate A1`, `revaluate 11` |
| `history <question>`   | Show revaluation history            | `history A1`, `history`        |
| `yes`                  | Confirm revaluation or marks change | `yes`                            |
| `no`                   | Cancel revaluation                  | `no`                             |

### Export

| Command          | Purpose               |
| ---------------- | --------------------- |
| `export excel` | Generate Excel report |
| `export pdf`   | Generate PDF report   |
| `print result` | Print/Save as PDF     |

### System

| Command  | Purpose        |
| -------- | -------------- |
| `help` | Show commands  |
| `more` | Next category  |
| `stop` | Stop assistant |

---

## 🛠️ Technology Stack

| Layer             | Technology                                 |
| ----------------- | ------------------------------------------ |
| Backend           | FastAPI 0.111+                             |
| Speech-to-Text    | Faster-Whisper 1.0+                        |
| Text-to-Speech    | pyttsx3 2.90 & Web Speech API              |
| Database          | SQLite (SQLAlchemy)                        |
| OCR               | Tesseract                                  |
| PDF Processing    | PyMuPDF + Poppler                          |
| DOCX Processing   | python-docx                                |
| Similarity Engine | rapidfuzz                                  |
| Frontend          | React 19 + TypeScript + Vite               |
| CSS Framework     | Tailwind CSS                               |
| UI Assets         | Lucide React, Framer Motion                |
| Export Engine     | pandas + openpyxl (Excel), reportlab (PDF) |

---

## 📁 Project Structure

```text
blind-evaluator/
├── backend/
│   ├── api/
│   │   ├── routes.py          # 16 REST endpoints
│   │   ├── models.py          # Pydantic schemas
│   │   └── export_routes.py   # Excel/PDF export
│   ├── db/
│   │   ├── models.py          # SQLAlchemy models
│   │   ├── crud.py            # CRUD operations
│   │   └── db_service.py      # Service layer
│   ├── evaluation/
│   │   ├── result_engine.py   # Best of N + Grade
│   │   ├── answer_key_engine.py
│   │   └── revaluation_engine.py
│   ├── voice/
│   │   ├── local_voice_assistant.py
│   │   ├── speech_to_text.py
│   │   ├── text_to_speech.py
│   │   ├── intent_engine.py
│   │   └── action_engine.py
│   ├── file_engine/
│   ├── parser/
│   ├── config.py              # Subject limits & server settings
│   └── app.py                 # FastAPI app initialization
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   └── App.tsx
│   └── package.json
├── data/
│   ├── answer_sheets/
│   ├── answer_keys/
│   └── blind_evaluator.db
├── scripts/
│   ├── run_project.bat        # Runs both backend & frontend
│   ├── run_project.ps1
│   ├── run_backend.bat        # Runs backend only
│   ├── run_backend.ps1
│   ├── run_frontend.bat       # Runs frontend only
│   └── run_frontend.ps1
├── requirements.txt
└── README.md
```

---

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/fnz78/Blind_Evaluator_AI_V2.0.git
cd Blind_Evaluator_AI_V2.0
```

### 2. Create Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate  # Windows
# or
source venv/bin/activate  # Mac/Linux
```

### 3. Install Backend Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Frontend Dependencies

```bash
cd frontend
npm install
cd ..
```

### 5. Run the Project

#### Option A: One-Click Startup Scripts (Windows/PowerShell)

For convenience, automation scripts are provided in the `scripts/` directory:

- **Run Everything (Backend + Frontend)**:
  - Double-click **`scripts/run_project.bat`** (or execute `.\scripts\run_project.ps1` in PowerShell). This launches both the backend and frontend in separate, persistent windows.
- **Run Backend Only**:
  - Run **`scripts/run_backend.bat`** (or `.\scripts\run_backend.ps1` in PowerShell).
- **Run Frontend Only**:
  - Run **`scripts/run_frontend.bat`** (or `.\scripts\run_frontend.ps1` in PowerShell).

#### Option B: Manual Execution

- **Run the Standalone Voice Assistant (Terminal)**:

  ```bash
  python -m backend.voice.local_voice_assistant
  ```
- **Run the FastAPI API Server**:

  ```bash
  python -m uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
  ```
- **Run the Frontend Web Console**:

  ```bash
  cd frontend
  npm run dev
  ```

  Open `http://localhost:5173` in your browser. The frontend links to the local FastAPI backend (port `8000`). If the backend server is offline, the interface automatically runs in an active simulator/sandbox mode for developer preview.

---

## 📊 Project Status

| Component          | Status              |
| ------------------ | ------------------- |
| Backend            | ✅ 100% Complete    |
| Voice Commands     | ✅ 29/29 Working    |
| Database           | ✅ 100% Complete    |
| API Layer          | ✅ 16 Endpoints     |
| Revaluation        | ✅ Full Audit Trail |
| Frontend           | ✅ 100% Complete    |
| Export (Excel/PDF) | ✅ 100% Complete    |
| Documentation      | ✅ 100% Complete    |

---

## 💾 Database Migration

After Phase 10, the database includes a new `revaluation_audit` table. Run this command to update/create your database tables if needed:

```bash
python -c "from backend.db.database import Base, engine; Base.metadata.create_all(engine)"
```

---

## 📊 Grading System

| Percentage | Grade | Description |
| ---------- | ----- | ----------- |
| 90%+       | O     | Outstanding |
| 80-89%     | A     | Excellent   |
| 70-79%     | B     | Very Good   |
| 60-69%     | C     | Good        |
| 50-59%     | D     | Pass        |
| Below 50%  | F     | Fail        |

---

## 🤝 Contributing

- Fork the repository
- Create a feature branch (`git checkout -b feature/amazing-feature`)
- Commit changes (`git commit -m 'Add amazing feature'`)
- Push to branch (`git push origin feature/amazing-feature`)
- Open a Pull Request

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

---

## 📞 Contact

Project Link: [https://github.com/fnz78/Blind_Evaluator_AI_V2.0.git](https://github.com/fnz78/Blind_Evaluator_AI_V2.0.git)

---

## 🙏 Acknowledgments

- [Faster-Whisper](https://github.com/guillaumekln/faster-whisper) - Speech recognition
- [FastAPI](https://fastapi.tiangolo.com/) - Backend framework
- [SQLAlchemy](https://www.sqlalchemy.org/) - ORM
- [pyttsx3](https://pypi.org/project/pyttsx3/) - Text-to-Speech
- [React](https://reactjs.org/) - Frontend framework

---

## 🏷️ Tags

- `blind-teacher`
- `accessibility`
- `voice-control`
- `evaluation`
- `ai-assistant`
- `offline`
- `fastapi`
- `whisper`
- `sqlite`

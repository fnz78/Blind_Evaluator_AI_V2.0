
# Blind Evaluator AI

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

### ✅ Completed Phases (1-12)

| Phase | Feature                               | Status |
| ----- | ------------------------------------- | ------ |
| 1     | Project Setup & Environment           | ✅     |
| 2     | Voice Infrastructure (Faster-Whisper) | ✅     |
| 2.5   | Fuzzy Intent Engine                   | ✅     |
| 2.6   | Marks Engine                          | ✅     |
| 3     | File Discovery & Document Reading     | ✅     |
| 4     | Question Parser & Navigation          | ✅     |
| 5A    | Database Integration                  | ✅     |
| 5B    | Session Recovery                      | ✅     |
| 6A    | Answer Extraction                     | ✅     |
| 6B    | Answer Reading                        | ✅     |
| 6C    | Smart Repeat Context                  | ✅     |
| 6D    | Evaluation Status Commands            | ✅     |
| 6E    | Summary Engine                        | ✅     |
| 7     | Voice Upgrade (Faster-Whisper)        | ✅     |
| 8     | Result Calculation Engine             | ✅     |
| 9     | Answer Key & Smart Reading            | ✅     |
| 10    | Revaluation Engine                    | ✅     |
| 11    | Frontend Dashboard (React)            | ✅     |
| 12    | Documentation & Export (Excel/PDF)    | ✅     |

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
    register_number VARCHAR(50) NOT NULL,
    question_no VARCHAR(10) NOT NULL,
    old_marks INTEGER NOT NULL,
    new_marks INTEGER NOT NULL,
    reason TEXT,
    similarity INTEGER,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);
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

| Command              | Purpose            |
| -------------------- | ------------------ |
| `give [N] marks`   | Assign N marks     |
| `add [N] marks`    | Add N marks        |
| `reduce [N] marks` | Reduce N marks     |
| `show marks`       | Show current marks |
| `show total marks` | Show total marks   |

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
| `check answer`       | Compare with answer key       |
| `load answer key`    | Manual load (auto-load works) |

### Revaluation

| Command                  | Purpose                  |
| ------------------------ | ------------------------ |
| `revaluate [question]` | Start revaluation        |
| `show history`         | Show revaluation history |
| `yes`                  | Confirm action           |
| `no`                   | Cancel action            |

### Export (Phase 12)

| Command          | Purpose               |
| ---------------- | --------------------- |
| `export excel` | Generate Excel report |
| `export pdf`   | Generate PDF report   |
| `print result` | Print/Save as PDF     |

### System

| Command           | Purpose        |
| ----------------- | -------------- |
| `help`          | Show commands  |
| `more commands` | Next category  |
| `stop`          | Stop assistant |

---

## 🛠️ Technology Stack

| Layer             | Technology                   |
| ----------------- | ---------------------------- |
| Backend           | FastAPI 0.111+               |
| Speech-to-Text    | Faster-Whisper 1.0+          |
| Text-to-Speech    | pyttsx3 2.90 & Web Speech API|
| Database          | SQLite (SQLAlchemy)          |
| PDF Processing    | PyMuPDF                      |
| DOCX Processing   | python-docx                  |
| Similarity Engine | rapidfuzz                    |
| Frontend          | React 19 + TypeScript + Vite |
| CSS Framework     | Tailwind CSS                 |
| UI Assets         | Lucide React, Framer Motion  |
| Export            | pandas, openpyxl, reportlab  |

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
│   └── app.py                 # FastAPI entry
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
├── requirements.txt
└── README.md
```

---

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/fnz78/Blind_Evaluator_AI_V2.0.git
cd blind-evaluator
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
```

### 5. Run the Voice Assistant

```bash
python -m backend.voice.local_voice_assistant
```

### 6. Run the API Server

```bash
uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
```

### 7. Run the Frontend (Optional)

```bash
cd frontend
npm run dev
```

Open [http://localhost:5173](http://localhost:5173) in your browser.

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

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

---

## 🙏 Acknowledgments

- [Faster-Whisper](https://github.com/guillaumekln/faster-whisper) - Speech recognition
- [FastAPI](https://fastapi.tiangolo.com/) - Backend framework
- [SQLAlchemy](https://www.sqlalchemy.org/) - ORM
- [pyttsx3](https://pypi.org/project/pyttsx3/) - Text-to-Speech
- [React](https://reactjs.org/) - Frontend framework

---

## 📞 Contact

Project Link: [https://github.com/fnz78/Blind_Evaluator_AI_V2.0](https://github.com/fnz78/Blind_Evaluator_AI_V2.0)

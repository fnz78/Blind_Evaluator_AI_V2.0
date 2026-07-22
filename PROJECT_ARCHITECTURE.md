# Blind Evaluator AI - Project Architecture

## 1. System Overview

Blind Evaluator AI is an offline, accessibility-first evaluation assistant designed for visually impaired teachers. The system operates primarily through voice commands, removing the need for a mouse, keyboard, or screen interaction.

### Core Principles

- **Voice-First**: All interactions are voice-driven
- **Offline**: No internet dependency
- **Accessible**: Designed for blind/partially blind teachers
- **Scalable**: Modular architecture for future expansion

---

## Phase-wise Architecture Breakdown

### PHASE 1: Project Setup & Environment

```text
┌─────────────────────────────────────────────┐
│ PROJECT ROOT CORE                           │
├─────────────────────────────────────────────┤
│ Python Environment                          │
│ Virtual Environment                         │
│ Project Folder Structure                    │
│ Git Setup                                   │
│ README Setup                                │
└─────────────────────────────────────────────┘
```

### PHASE 2: Voice Infrastructure

```text
┌─────────────────────────────────────────────┐
│ VOICE COMMAND ENGINE                        │
├─────────────────────────────────────────────┤
│ Faster-Whisper Integration                  │
│ Microphone Capture                          │
│ Speech To Text                              │
│ Continuous Listening                        │
│ Voice Activity Detection                    │
└─────────────────────────────────────────────┘
```

### PHASE 2.5: Intent Recognition

```text
┌─────────────────────────────────────────────┐
│ INTENT RECOGNITION ENGINE                   │
├─────────────────────────────────────────────┤
│ RapidFuzz Matching                          │
│ Alias Detection                             │
│ Accent Tolerance                            │
│ Command Recovery                            │
│ Intent Mapping                              │
│ Number Extraction                           │
└─────────────────────────────────────────────┘
```

### PHASE 2.6: Marks Engine

```text
┌─────────────────────────────────────────────┐
│ MARKS ENGINE                                │
├─────────────────────────────────────────────┤
│ Give Marks                                  │
│ Add Marks                                   │
│ Reduce Marks                                │
│ Total Marks                                 │
│ Voice Confirmation                          │
│ Marks Validation                            │
│ Section Limits (A:3, B:5, C:10)             │
└─────────────────────────────────────────────┘
```

### PHASE 3: File Discovery

```text
┌─────────────────────────────────────────────┐
│ FILE DISCOVERY SYSTEM                       │
├─────────────────────────────────────────────┤
│ Scan Files (.txt, .pdf, .docx)              │
│ File Indexing                               │
│ Open File By Number                         │
│ Open Latest File                            │
│ Document Reading (PDF/DOCX/TXT)             │
└─────────────────────────────────────────────┘
```

### PHASE 4: Question Parser

```text
┌─────────────────────────────────────────────┐
│ QUESTION PARSER                             │
├─────────────────────────────────────────────┤
│ Question Detection                          │
│ Section Detection                           │
│ Answer Extraction                           │
│ Student Detail Extraction                   │
│ Question Navigation                         │
│ Go To Question                              │
└─────────────────────────────────────────────┘
```

### PHASE 5A: Database Integration

```text
┌─────────────────────────────────────────────┐
│ SQLITE STORAGE SYSTEM                       │
├─────────────────────────────────────────────┤
│ Student Storage                             │
│ Question Storage                            │
│ Marks Storage                               │
│ Evaluation Sessions                         │
│ Auto Save                                   │
│ Tables: students, evaluations, sessions     │
└─────────────────────────────────────────────┘
```

### PHASE 5B: Session Recovery

```text
┌─────────────────────────────────────────────┐
│ SESSION RECOVERY SYSTEM                     │
├─────────────────────────────────────────────┤
│ Load Previous Session                       │
│ Restore Marks                               │
│ Restore Current Question                    │
│ Restore Total Marks                         │
│ Resume Evaluation After Crash               │
└─────────────────────────────────────────────┘
```

### PHASE 6A: Answer Extraction

```text
┌─────────────────────────────────────────────┐
│ ANSWER EXTRACTION                           │
├─────────────────────────────────────────────┤
│ Parse Question-Answer Blocks                │
│ Store Answer Text                           │
│ Associate Answers with Questions            │
└─────────────────────────────────────────────┘
```

### PHASE 6B: Answer Reading

```text
┌─────────────────────────────────────────────┐
│ ANSWER READING ENGINE                       │
├─────────────────────────────────────────────┤
│ Read Student Answer                         │
│ Voice Feedback                              │
│ Command: "read answer"                      │
└─────────────────────────────────────────────┘
```

### PHASE 6C: Smart Repeat Context

```text
┌─────────────────────────────────────────────┐
│ SMART REPEAT ENGINE                         │
├─────────────────────────────────────────────┤
│ Store Last Spoken Content                   │
│ Repeat Last Content                         │
│ Context-Aware Repeat                        │
└─────────────────────────────────────────────┘
```

### PHASE 6D: Evaluation Status

```text
┌─────────────────────────────────────────────┐
│ EVALUATION STATUS                           │
├─────────────────────────────────────────────┤
│ Where Am I                                  │
│ Current Question                            │
│ Evaluation Progress                         │
│ Commands: where am i, status                │
└─────────────────────────────────────────────┘
```

### PHASE 6E: Summary Engine

```text
┌─────────────────────────────────────────────┐
│ SUMMARY ENGINE                              │
├─────────────────────────────────────────────┤
│ Read All Marks                              │
│ Section-wise Totals                         │
│ Best of N Information                       │
│ Command: summary                            │
└─────────────────────────────────────────────┘
```

### PHASE 7: Voice Upgrade

```text
┌─────────────────────────────────────────────┐
│ VOICE UPGRADE                               │
├─────────────────────────────────────────────┤
│ Replaced Vosk with Faster-Whisper           │
│ Improved Number Recognition (1-20)          │
│ Better Accent Tolerance                     │
│ Faster Processing                           │
└─────────────────────────────────────────────┘
```

### PHASE 8: Result Engine (Current)

```text
┌─────────────────────────────────────────────┐
│ RESULT ENGINE                               │
├─────────────────────────────────────────────┤
│ Best of N Calculation                       │
│ Section A: Best 5 of 7 (15 marks)           │
│ Section B: Best 5 of 7 (25 marks)           │
│ Section C: Best 2 of 3 (20 marks)           │
│ Total: 60 marks                             │
│ Grade Calculation (O, A, B, C, D, F)        │
│ Database: final_results table               │
│ Commands: finish evaluation, show result    │
└─────────────────────────────────────────────┘
```

### PHASE 9: Answer Key & Smart Reading (Next)

```text
┌─────────────────────────────────────────────┐
│ ANSWER KEY ENGINE                           │
├─────────────────────────────────────────────┤
│ Answer Key Loading (Auto-load by subject)   │
│ Similarity Matching (RapidFuzz)             │
│ Wrong Answer Detection                      │
│ Attended Questions Only                     │
│ Section-wise Marks Reading                  │
│ Voice Guide for New Users                   │
│ Check Answer Command                        │
│ Load Answer Key Command                     │
│ Commands: check answer, attended questions  │
└─────────────────────────────────────────────┘
```

### PHASE 10: Revaluation Engine

```text
┌─────────────────────────────────────────────┐
│ REVALUATION ENGINE                          │
├─────────────────────────────────────────────┤
│ Revaluate Any Question Anytime              │
│ Give/Add/Reduce Marks                       │
│ Audit Trail with Database                   │
│ History Command                             │
│ Evidence Display (Student vs Expected)      │
│ Similarity Score & Keyword Analysis         │
│ Section Validation (A:3, B:5, C:10)         │
│ Works After "finish"                        │
│ Cancellation Support                        │
│ Commands: revaluate, history, yes, no       │
└─────────────────────────────────────────────┘
```

### PHASE 11: Frontend Dashboard & Accessibility Controls

```text
┌─────────────────────────────────────────────┐
│ FRONTEND DASHBOARD                          │
├─────────────────────────────────────────────┤
│ Real-time Session & Progress Monitor        │
│ Dynamic File Browser & Thumbnails           │
│ Synchronized Web Speech TTS (React Context) │
│ Accessibility controls (Large font, Speed)  │
│ Keyboard Shortcuts & ARIA Tag Navigation    │
│ Glow Status Matrix (Attended/Unattended)    │
└─────────────────────────────────────────────┘
```

### PHASE 12: Documentation & Export System

```text
┌─────────────────────────────────────────────┐
│ EXPORT & DOCUMENTATION SYSTEM               │
├─────────────────────────────────────────────┤
│ Excel Spreadsheet Generation (Pandas)       │
│ PDF Grade Certificate Generation (ReportLab)│
│ Print-ready HTML Scorecard Layout           │
│ Download Buttons & Print Handlers           │
│ Voice control intents (export, print)       │
└─────────────────────────────────────────────┘
```

### PHASE 13: Security & Optimization

```text
┌─────────────────────────────────────────────┐
│ SECURITY & OPTIMIZATION                     │
├─────────────────────────────────────────────┤
│ Error Handling                              │
│ Voice Accuracy Tuning                       │
│ Session Auto-save                           │
│ Production Readiness                        │
└─────────────────────────────────────────────┘
```

---

## Complete Data Flow

```text
## Complete Data Flow

```text
Teacher Voice
      ↓
Faster-Whisper (STT)
      ↓
Intent Engine (Fuzzy + Aliases)
      ↓
Action Engine (Commands)
      ↓
Session State (Current Data)
      ↓
Evaluation Engine (Best of N)
      ↓
Result Engine (Grade)
      ↓
Revaluation Engine (Audit Trail) ← NEW
      ↓
Database (SQLite)
      ↓
Voice Feedback (TTS)
```

---

## Database Schema

### students

| Column          | Type        |
| --------------- | ----------- |
| id              | INTEGER PK  |
| student_name    | TEXT        |
| register_number | TEXT UNIQUE |
| subject         | TEXT        |

### evaluations

| Column          | Type       |
| --------------- | ---------- |
| id              | INTEGER PK |
| register_number | TEXT       |
| question_no     | TEXT       |
| section         | TEXT       |
| marks           | INTEGER    |

### sessions

| Column           | Type       |
| ---------------- | ---------- |
| id               | INTEGER PK |
| register_number  | TEXT       |
| current_question | INTEGER    |
| total_marks      | INTEGER    |

### final_results

| Column          | Type        |
| --------------- | ----------- |
| id              | INTEGER PK  |
| register_number | TEXT UNIQUE |
| total_marks     | INTEGER     |
| percentage      | INTEGER     |
| grade           | TEXT        |
| section_a       | INTEGER     |
| section_b       | INTEGER     |
| section_c       | INTEGER     |
| evaluated_at    | TEXT        |

### Revaluation_Audit_Table

column | type| constraint
| id | INTEGER | PRIMARY KEY |
│ register_number | VARCHAR(50)|
│ question_no | VARCHAR(10) |
│ old_marks | INTEGER |
│ new_marks | INTEGER |
│ reason | TEXT |
│ similarity | INTEGER |
│ timestamp | DATETIME |

---

## Grading System

| Percentage | Grade | Description |
| ---------- | ----- | ----------- |
| 90%+       | O     | Outstanding |
| 80-89%     | A     | Excellent   |
| 70-79%     | B     | Very Good   |
| 60-69%     | C     | Good        |
| 50-59%     | D     | Pass        |
| Below 50%  | F     | Fail        |

---

## Voice Commands Summary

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

### answer key

| Command                | Purpose                       |
| ---------------------- | ----------------------------- |
| `attended questions` | Show attempted questions      |
| `attended summary`   | Detailed overview             |
| `check answer`       | Compare with answer key       |
| `load answer key`    | Manual load (auto-load works) |

### Revaluation (Phase 10)

| Command                  | Purpose                             | Example                            |
| ------------------------ | ----------------------------------- | ---------------------------------- |
| `revaluate <question>` | Start revaluation                   | `revaluate A1`, `revaluate 11` |
| `history <question>`   | Show revaluation history            | `history A1`, `history`        |
| `yes`                  | Confirm revaluation or marks change | `yes`                            |
| `no`                   | Cancel revaluation                  | `no`                             |

### System

| Command  | Purpose        |
| -------- | -------------- |
| `help` | Show commands  |
| `more` | Next category  |
| `stop` | Stop assistant |

---

## Technology Stack

| Layer             | Technology                                  |
| ----------------- | ------------------------------------------- |
| Backend           | FastAPI                                     |
| Speech-to-Text    | Faster-Whisper                              |
| Text-to-Speech    | pyttsx3 & Browser HTML5 SpeechSynthesis     |
| Database          | SQLite (SQLAlchemy)                         |
| OCR               | Tesseract                                   |
| PDF Processing    | PyMuPDF + Poppler                           |
| DOCX Processing   | python-docx                                 |
| Similarity Engine | rapidfuzz                                   |
| Frontend          | React 19 + TypeScript + Vite + Tailwind CSS |
| Export Engine     | pandas + openpyxl (Excel), reportlab (PDF)  |

---

## Deployment Architecture

```text
┌─────────────────────────────────────────────┐
│ RENDER (Backend)                            │
├─────────────────────────────────────────────┤
│ FastAPI Server                              │
│ SQLite Database                             │
│ Voice Processing                            │
│ File Storage                                │
└─────────────────────────────────────────────┘
                      ↑
                      │
┌─────────────────────────────────────────────┐
│ NETLIFY (Frontend)                          │
├─────────────────────────────────────────────┤
│ HTML/CSS/JS Dashboard                       │
│ API Calls to Backend                        │
│ Real-time Updates                           │
└─────────────────────────────────────────────┘
```

---

## Phase Status

| Phase | Status      | Completion |
| ----- | ----------- | ---------- |
| 1     | ✅ Complete | 100%       |
| 2     | ✅ Complete | 100%       |
| 2.5   | ✅ Complete | 100%       |
| 2.6   | ✅ Complete | 100%       |
| 3     | ✅ Complete | 100%       |
| 4     | ✅ Complete | 100%       |
| 5A    | ✅ Complete | 100%       |
| 5B    | ✅ Complete | 100%       |
| 6A    | ✅ Complete | 100%       |
| 6B    | ✅ Complete | 100%       |
| 6C    | ✅ Complete | 100%       |
| 6D    | ✅ Complete | 100%       |
| 6E    | ✅ Complete | 100%       |
| 7     | ✅ Complete | 100%       |
| 8     | ✅ Complete | 100%       |
| 9     | ✅ Complete | 100%       |
| 10    | ✅ Complete | 100%       |
| 11    | ✅ Complete | 100%       |
| 12    | ✅ Complete | 100%       |
| 13    | ⏳ Pending  | 0%         |

---

## Key Files by Phase

| Phase | Key Files                                                                                                                    |
| ----- | ---------------------------------------------------------------------------------------------------------------------------- |
| 1     | `backend/main.py`, `requirements.txt`                                                                                    |
| 2     | `backend/voice/speech_to_text.py`, `text_to_speech.py`                                                                   |
| 2.5   | `backend/voice/intent_engine.py`, `fuzzy_matcher.py`                                                                     |
| 2.6   | `backend/voice/action_engine.py` (marks section)                                                                           |
| 3     | `backend/file_engine/` (all files)                                                                                         |
| 4     | `backend/parser/question_parser.py`                                                                                        |
| 5A/5B | `backend/db/` (all files)                                                                                                  |
| 6A-6E | `backend/voice/action_engine.py` (various intents)                                                                         |
| 7     | `backend/voice/speech_to_text.py` (Whisper)                                                                                |
| 8     | `backend/evaluation/result_engine.py`                                                                                      |
| 9     | `backend/evaluation/answer_key_engine.py`                                                                                  |
| 9     | `backend/parser/answer_key_parser.py`                                                                                      |
| 9     | `backend/config.py`                                                                                                        |
| 10    | `backend/evaluation/revaluation_engine.py`                                                                                 |
| 10    | `backend/evaluation/validation_engine.py`                                                                                  |
| 10    | `backend/evaluation/pending_action_handler.py`                                                                             |
| 10    | `backend/db/models.py` (RevaluationAudit)                                                                                  |
| 11    | `frontend/src/contexts/VoiceContext.tsx`, `frontend/src/pages/Dashboard.tsx`, `frontend/src/pages/Settings.tsx`        |
| 12    | `backend/api/export_routes.py`, `frontend/src/services/api.ts`, `frontend/src/pages/Results.tsx`, `docs/PHASE_12.md` |

---

## Conclusion

The Blind Evaluator AI architecture follows a modular, phase-based approach that prioritizes accessibility, offline functionality, and voice-first interaction. Phase 12 (Documentation & Export System) is now complete, bringing the project close to final production readiness.

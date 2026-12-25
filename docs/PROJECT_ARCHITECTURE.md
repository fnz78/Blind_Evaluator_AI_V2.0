# Blind Evaluator V2.0 — Project Architecture

## 1. System Overview

**Blind Evaluator V2.0** is an accessibility-first, voice-controlled answer sheet evaluation assistant designed for blind and partially blind teachers. It combines a **FastAPI** backend, **SQLite** persistence, **Faster-Whisper** speech recognition, and a **React + TypeScript** web console so teachers can discover answer sheets, compare student answers with answer keys, assign or revaluate marks, and export official reports independently.

### Core Principles

- **Voice-First**: 34 recognized voice intents plus keyboard shortcuts and spoken feedback.
- **Offline-Capable**: Local Faster-Whisper transcription, local SQLite storage, and local `pyttsx3` TTS (with automatic browser Web Speech API fallback when deployed remotely).
- **Accessible**: High-contrast warm greige/charcoal theme, ARIA live announcements, zoom/large-font controls, eye protection, magnifier mode, and hover Read Aloud.
- **Modular & Auditable**: Separate engines for parsing, matching, validation, Best-of-N scoring, revaluation audit trails, and exports.

---

## 2. High-Level System Architecture

```mermaid
flowchart LR
    Teacher["Teacher (Voice / Keyboard / Mouse)"]

    subgraph Frontend["Frontend (React 19 + TypeScript + Vite)"]
        UI["Dashboard & SplashScreen"]
        Mic["Microphone (MediaRecorder)"]
        A11y["LiveAnnouncer & Web Speech TTS Fallback"]
        Client["Axios API Client (api.ts)"]
    end

    subgraph Backend["Backend (FastAPI — 27 Endpoints)"]
        API["REST & Export Routers (routes.py, export_routes.py)"]
        Voice["Voice Pipeline (Whisper STT, Normalizer, RapidFuzz, Action Engine)"]
        Parse["File & Parser Engines (PyMuPDF, python-docx, TXT)"]
        Eval["Evaluation Engines (Validation, Answer Key, Best-of-N, Revaluation)"]
        TTS["Local TTS (pyttsx3)"]
        DB["SQLAlchemy Service Layer (db_service.py)"]
    end

    SQLite[("SQLite (data/blind_evaluator.db)")]
    Files[("data/answer_sheets & data/answer_keys")]
    CLI["Standalone CLI Assistant (local_voice_assistant.py)"]

    Teacher --> UI
    Teacher --> Mic
    Teacher --> CLI
    UI --> Client
    Mic -->|".webm audio"| Client
    Client --> API
    API --> Voice
    API --> Parse
    API --> Eval
    API --> TTS
    API --> DB
    CLI --> Voice
    CLI --> TTS
    Parse --> Files
    Eval --> Files
    DB --> SQLite
    Voice --> Eval
    Voice --> DB
    UI --> A11y
```

---

## 3. Voice & Command Processing Flow

```mermaid
flowchart TD
    A["Input: Browser .webm audio / CLI mic / Text command"] --> B["Speech-to-Text (Faster-Whisper base, CPU int8)"]
    B --> C["command_normalizer.py (word-boundary fixes)"]
    C --> D["intent_engine.py (strict rules + RapidFuzz aliases)"]
    D --> E["action_engine.py (34 intents)"]
    E --> F["session_state.py + validation_engine.py"]
    F --> G["result_engine.py / answer_key_engine.py / revaluation_engine.py"]
    G --> H["SQLite via db_service.py"]
    H --> I["JSON Response + Spoken Feedback (pyttsx3 or Web Speech API)"]
```

---

## 4. Repository Layout

```text
Blind_evaluator_v2.0/
├── backend/
│   ├── api/
│   │   ├── routes.py            # 22 REST, session, voice & TTS endpoints
│   │   ├── export_routes.py     # 3 export endpoints (Excel, PDF, HTML)
│   │   └── models.py            # Pydantic request/response schemas
│   ├── db/
│   │   ├── database.py          # SQLAlchemy engine & SessionLocal
│   │   ├── models.py            # 5 ORM table models
│   │   ├── crud.py              # Raw SQLAlchemy queries
│   │   ├── db_service.py        # Safe DB wrappers (try/finally close + rollback)
│   │   ├── schemas.py           # DB Pydantic schemas
│   │   └── init_db.py           # One-time table creation script
│   ├── evaluation/
│   │   ├── answer_key_engine.py # 60% keyword + 40% RapidFuzz scoring
│   │   ├── result_engine.py     # Best-of-N totals & grade calculation
│   │   ├── revaluation_engine.py# Post-evaluation mark updates & history
│   │   ├── validation_engine.py # Per-question, section & total mark caps
│   │   ├── pending_action_handler.py
│   │   ├── db_integration.py
│   │   └── resume_evaluation.py
│   ├── file_engine/             # Discovery, indexing, PDF/DOCX/TXT reading & cleaning
│   ├── parser/                  # Student, question & answer key parsers
│   ├── services/                # voice_service.py command orchestrator
│   ├── voice/                   # STT, TTS, normalizer, aliases, intents & action engine
│   ├── app.py                   # FastAPI app, CORS (ALLOWED_ORIGINS) & 2 health routes
│   ├── main.py                  # Uvicorn launcher
│   ├── config.py                # API_HOST, API_PORT, paths & subject mark limits
│   └── path_utils.py            # Root path helper
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── a11y/LiveAnnouncer.tsx
│   │   │   ├── common/Button.tsx, Card.tsx, WelcomeBanner.tsx
│   │   │   └── voice/Microphone.tsx, WaveAnimation.tsx
│   │   ├── contexts/SessionContext.tsx, VoiceContext.tsx
│   │   ├── hooks/useKeyboardShortcuts.ts
│   │   ├── pages/SplashScreen.tsx, Dashboard.tsx
│   │   ├── services/api.ts
│   │   ├── types/index.ts
│   │   ├── App.tsx, main.tsx, index.css
│   ├── vercel.json
│   └── package.json
├── data/
│   ├── answer_keys/             # Subject answer key .txt files
│   ├── answer_sheets/           # Sample papers (.txt, .pdf, .docx)
│   └── blind_evaluator.db       # SQLite database (gitignored)
├── docs/                        # Project architecture, API, deployment & phase docs
├── scripts/                     # DB inspection/creation helper Python scripts
├── tests/                       # Verification scripts
├── Procfile                     # PaaS backend start command
├── requirements.txt
├── LICENSE.md                   # MIT License
└── README.md
```

---

## 5. Database Schema (5 SQLite Tables)

```mermaid
erDiagram
    students {
        int id PK
        string student_name
        string register_number UK
        string subject
    }
    evaluations {
        int id PK
        string register_number
        string question_no
        string section
        int marks
    }
    sessions {
        int id PK
        string register_number
        int current_question
        int total_marks
    }
    final_results {
        int id PK
        string register_number UK
        int total_marks
        int percentage
        string grade
        int section_a
        int section_b
        int section_c
        string evaluated_at
    }
    revaluation_audit {
        int id PK
        string register_number
        string question_no
        int old_marks
        int new_marks
        string reason
        int similarity
        string timestamp
    }
```

---

## 6. Evaluation Rules & Grading System

### Best-of-N Section Configuration (`backend/config.py`)

| Section | Total Questions | Best N Counted | Max per Question | Section Max |
| --- | --- | --- | --- | --- |
| **A** | 7 | 5 | 3 | 15 |
| **B** | 7 | 5 | 5 | 25 |
| **C** | 3 | 2 | 10 | 20 |
| **Total** | **17** | **12** | — | **60** |

### Grade Scale (`backend/evaluation/result_engine.py`)

| Percentage | Grade | Description |
| --- | --- | --- |
| `>= 90%` | `O` | Outstanding |
| `80% – 89.99%` | `A` | Excellent |
| `70% – 79.99%` | `B` | Very Good |
| `60% – 69.99%` | `C` | Good |
| `50% – 59.99%` | `D` | Pass |
| `< 50%` | `F` | Fail |

---

## 7. Voice Command Intents (34 in `backend/voice/commands.py`)

| Category | Intents |
| --- | --- |
| **Navigation (4)** | `next`, `previous`, `repeat`, `go_to_question` |
| **Reading & Answer Keys (4)** | `read_answer`, `check_answer`, `load_answer_key`, `attended_questions` |
| **Marks (5)** | `give_marks`, `add_marks`, `reduce_marks`, `show_marks`, `show_total_marks` |
| **Evaluation Status (4)** | `where_am_i`, `current_question`, `evaluation_status`, `summary` |
| **File Management (5)** | `scan_files`, `open_latest_file`, `open_file`, `read_file`, `close_file` |
| **Results (2)** | `finish_evaluation`, `show_result` |
| **Revaluation (2)** | `revaluate`, `show_history` |
| **Exports (3)** | `export_excel`, `export_pdf`, `print_result` |
| **System & Confirm (5)** | `help`, `more_commands`, `yes`, `no`, `stop` |

---

## 8. Technology Stack (Verified)

| Layer | Technologies |
| --- | --- |
| **Backend API** | FastAPI, Uvicorn, Pydantic v2 |
| **Speech-to-Text** | Faster-Whisper (`base`, CPU `int8`), `sounddevice` (lazy-loaded for CLI mode only) |
| **Text-to-Speech** | `pyttsx3` (local host) + Browser Web Speech API fallback (remote/cloud) |
| **Database** | SQLite + SQLAlchemy 2.0+ |
| **Document Parsing** | PyMuPDF (`fitz`), `python-docx`, UTF-8 `.txt` |
| **Matching & Scoring** | RapidFuzz (40% fuzzy + 60% keyword similarity) |
| **Exports** | `pandas` + `openpyxl` (`.xlsx`), `reportlab` (`.pdf`), HTML print view |
| **Frontend** | React 19.2, TypeScript 6.0, Vite 8.1, Tailwind CSS 4.3, Axios, React Router 7, Lucide React |

---

## 9. Deployment Architecture (Recommended Free Tier)

```mermaid
flowchart LR
    Browser["User Browser (HTTPS Mic Access)"]
    Vercel["Vercel (Frontend: frontend/dist)"]
    HFSpace["Hugging Face Spaces (Docker, 16 GB RAM CPU)"]
    SQLite[("SQLite (ephemeral demo DB)")]

    Browser --> Vercel
    Browser -->|"VITE_API_BASE_URL"| HFSpace
    HFSpace --> SQLite
```

- **Why Hugging Face Spaces over Render Free?** Faster-Whisper `base` + `pandas` + PyMuPDF requires ~500 MB–1 GB RAM, which risks OOM on 512 MB free tiers.
- **Persistence note**: Free container filesystems reset on redeploy; for persistent cloud records, migrate SQLite to a managed Postgres database (e.g., Supabase or Neon).
- **Details**: See [CLOUD_DEPLOYMENT.md](./CLOUD_DEPLOYMENT.md) and [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md).

---

## 10. Phase Completion Map (Phases 1–13)

| Phase | Scope | Key Files |
| --- | --- | --- |
| **1** | Setup & environment | `requirements.txt`, `backend/main.py`, `backend/config.py` |
| **2 & 7** | Voice STT/TTS & Faster-Whisper upgrade | `backend/voice/speech_to_text.py`, `text_to_speech.py` |
| **2.5** | Fuzzy intent & normalization | `backend/voice/command_normalizer.py`, `command_aliases.py`, `intent_engine.py`, `fuzzy_matcher.py` |
| **2.6 & 6** | Marks, navigation, repeat, status & summary | `backend/voice/action_engine.py`, `session_state.py` |
| **3** | File discovery & PDF/DOCX/TXT reading | `backend/file_engine/*` |
| **4** | Student & question parsing | `backend/parser/student_parser.py`, `question_parser.py` |
| **5A & 5B** | SQLite persistence & session recovery | `backend/db/*`, `backend/evaluation/resume_evaluation.py` |
| **8** | Best-of-N results & grading | `backend/evaluation/result_engine.py` |
| **9** | Answer key loading & similarity scoring | `backend/evaluation/answer_key_engine.py`, `backend/parser/answer_key_parser.py` |
| **10** | Revaluation & audit trail | `backend/evaluation/revaluation_engine.py`, `validation_engine.py`, `pending_action_handler.py` |
| **11** | Accessible React dashboard | `frontend/src/pages/Dashboard.tsx`, `contexts/*`, `components/*`, `hooks/useKeyboardShortcuts.ts` |
| **12** | Exports & documentation | `backend/api/export_routes.py`, `docs/*` |
| **13** | Cleanup, CORS config & cloud safety | `backend/app.py`, `backend/voice/speech_to_text.py`, `frontend/src/contexts/VoiceContext.tsx` |

*(For API schemas see [API_DOCS.md](./API_DOCS.md); for accessibility details see [ACCESSIBILITY.md](./ACCESSIBILITY.md).)*

# Blind Evaluator v2.0

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Vercel-000000?style=for-the-badge&logo=vercel)](https://blind-evaluator-v2-0.vercel.app)

An accessibility-first, voice-controlled answer sheet evaluation assistant designed for visually impaired teachers. It pairs a **FastAPI** backend, **PostgreSQL (Supabase)** / **SQLite** persistence, **Faster-Whisper** speech recognition, and a **React + TypeScript** dashboard so teachers can open answer sheets, compare student answers against keys, assign/revaluate marks, and export reports with voice or keyboard shortcuts.

> **Live Demo:** [https://blind-evaluator-v2-0.vercel.app](https://blind-evaluator-v2-0.vercel.app) *(HTTPS-enabled for browser microphone access)*

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111+-009688.svg)
![React](https://img.shields.io/badge/React-19-61DAFB.svg)
![TypeScript](https://img.shields.io/badge/TypeScript-6-3178C6.svg)
![SQLite](https://img.shields.io/badge/Database-Supabase%20%7C%20SQLite-003B57.svg)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

---

## Key Features

- **Voice-Controlled Evaluation**: Browser microphone capture (`MediaRecorder`) uploaded to the FastAPI backend and transcribed locally with **Faster-Whisper** (`int8` CPU). Also supports a standalone offline CLI assistant.
- **Fuzzy Intent Recognition**: Normalizes misheard transcripts and matches commands with **RapidFuzz** across navigation, marking, answer checking, revaluation, and export intents.
- **Answer Sheet Parsing**: Extracts student metadata, sections (`A`, `B`, `C`), questions, and answers from `.txt`, `.pdf` (PyMuPDF), and `.docx` (`python-docx`) files.
- **Answer Key Comparison**: Auto-loads subject answer keys and combines fuzzy similarity (40%) with keyword matching (60%) to suggest marks and highlight matched/missing keywords.
- **Best-of-N Grading & Validation**: Enforces non-negative, per-question, section, and total caps; computes grades (`O`, `A`, `B`, `C`, `D`, `F`) using Best-of-N rules (Section A: 5/7, Section B: 5/7, Section C: 2/3, total 60).
- **Revaluation & Audit Trail**: Supports post-evaluation mark updates while storing every change (`old_marks`, `new_marks`, `reason`, `similarity`, `timestamp`) in SQLite.
- **Session Persistence**: Saves evaluation progress and marks to SQLite so sessions can be resumed after restarts.
- **Report Exports**: Generates downloadable **Excel** (`.xlsx`), **PDF** certificates (`reportlab`), and printable **HTML** reports.
- **Accessible Web Console**: High-contrast React UI with ARIA live announcements, keyboard shortcuts, zoom/font controls, eye-protection mode, and browser Web Speech API fallback for TTS.

---

## Tech Stack

| Layer | Technologies |
| --- | --- |
| **Backend API** | FastAPI, Uvicorn, Pydantic |
| **Database** | SQLite, SQLAlchemy ORM |
| **Speech-to-Text** | Faster-Whisper (`base`, CPU `int8`), `sounddevice` (CLI mode only) |
| **Text-to-Speech** | `pyttsx3` (local desktop) + Web Speech API fallback (browser) |
| **Document Parsing** | PyMuPDF (`fitz`), `python-docx` |
| **Matching & Scoring** | RapidFuzz |
| **Exports** | pandas, openpyxl, ReportLab |
| **Frontend** | React 19, TypeScript, Vite, Tailwind CSS, Axios, Lucide React |

---

## Project Structure

```text
Blind_evaluator_v2.0/
├── backend/
│   ├── api/
│   │   ├── routes.py            # REST API & voice command endpoints
│   │   ├── export_routes.py     # Excel, PDF, and HTML export endpoints
│   │   └── models.py            # Pydantic request/response schemas
│   ├── db/
│   │   ├── database.py          # SQLAlchemy engine & session setup
│   │   ├── models.py            # ORM tables
│   │   ├── crud.py              # Database queries
│   │   ├── db_service.py        # Safe DB service wrappers
│   │   └── init_db.py           # Table initialization script
│   ├── evaluation/              # Result, answer key, validation & revaluation engines
│   ├── file_engine/             # File scanning, indexing & PDF/DOCX/TXT reading
│   ├── parser/                  # Student, question & answer key parsers
│   ├── services/                # Command orchestration service
│   ├── voice/                   # STT, TTS, normalizer, aliases, intents & action engine
│   ├── app.py                   # FastAPI application entry point
│   ├── main.py                  # Uvicorn launcher
│   └── config.py                # Server, path & subject mark configuration
├── frontend/
│   ├── src/
│   │   ├── components/          # Microphone, live announcer, welcome banner & UI primitives
│   │   ├── contexts/            # Session & voice state providers
│   │   ├── hooks/               # Keyboard shortcut handlers
│   │   ├── pages/               # SplashScreen & Dashboard
│   │   ├── services/api.ts      # Axios API client
│   │   └── types/               # TypeScript interfaces
│   ├── vercel.json              # SPA routing config for Vercel
│   └── package.json
├── data/
│   ├── answer_keys/             # Subject answer key files
│   ├── answer_sheets/           # Sample student papers (.txt, .pdf, .docx)
│   └── blind_evaluator.db       # SQLite database (gitignored)
├── scripts/                     # Database inspection/creation helper scripts
├── tests/                       # Verification & test scripts
├── docs/                        # Phase notes & deployment guides
├── Procfile                     # Process command for cloud hosting
├── requirements.txt
└── README.md
```

---

## Getting Started (Local Development)

### Prerequisites

- **Python** 3.10+
- **Node.js** 18+ and **npm**
- **Microphone** (optional; manual text commands and keyboard shortcuts work without one)

### 1. Clone the Repository

```bash
git clone https://github.com/fnz78/Blind_Evaluator_V2.0.git
cd Blind_Evaluator_V2.0
```

### 2. Backend Setup

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS / Linux:
# source venv/bin/activate

pip install -r requirements.txt
```

*(First time running Faster-Whisper will download the `base` model weights (~140 MB) into your local cache.)*

Initialize the database (only needed if `data/blind_evaluator.db` does not exist yet):

```bash
python -m backend.db.init_db
```

Start the FastAPI server:

```bash
python -m uvicorn backend.app:app --reload --host <YOUR_HOST> --port <YOUR_PORT>
```

- API base URL: `http://<YOUR_HOST>:<YOUR_PORT>`
- Interactive Swagger docs: `http://<YOUR_HOST>:<YOUR_PORT>/docs`

### 3. Frontend Setup

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Create `frontend/.env` if you need to point at a different backend URL:

```env
VITE_API_BASE_URL=<YOUR_API_URL>
```

Open `http://localhost:<FRONTEND_PORT>` in your browser.

### 4. Standalone Voice Assistant (CLI Mode)

To run the terminal-only offline voice loop using your local microphone and desktop speakers:

```bash
venv\Scripts\activate
python -m backend.voice.local_voice_assistant
```

---

## API Documentation

Interactive REST API documentation is available automatically via Swagger UI at `<YOUR_API_URL>/docs` when the backend server is running locally.

---

## Voice Commands & Keyboard Shortcuts

### Voice Commands

- **Files**: `scan files`, `open file <number>`, `open latest file`, `read file`, `close file`
- **Navigation**: `next`, `previous`, `repeat`, `question <number>`, `where am i`, `current question`
- **Reading & Keys**: `answer`, `load answer key`, `check answer`, `attended questions`
- **Marks**: `give <n> marks`, `add <n> marks`, `reduce <n> marks`, `show marks`, `total marks`
- **Results & Review**: `status`, `summary`, `finish evaluation`, `show result`, `revaluate <q>`, `history`, `yes`, `no`
- **Export & System**: `export excel`, `export pdf`, `print result`, `help`, `more commands`, `stop`

### Keyboard Shortcuts (Web Console)

| Key | Action |
| --- | --- |
| `Space` | Start / stop microphone recording |
| `ArrowLeft` / `ArrowRight` | Previous / next question |
| `C` | Check answer against answer key |
| `0`–`9` | Assign 0–9 marks |
| `T` | Assign 10 marks |
| `H` | Announce shortcut help |

---

## Environment Variables

### Backend

| Variable | Default | Purpose |
| --- | --- | --- |
| `API_HOST` | `<YOUR_HOST>` | Server bind host |
| `API_PORT` | `<YOUR_PORT>` | Server bind port |
| `ALLOWED_ORIGINS` | `<YOUR_ALLOWED_ORIGINS>` | Comma-separated CORS origins for production (e.g. `https://your-app.vercel.app`) |
| `DATABASE_URL` | local SQLite | Optional PostgreSQL URI (e.g. Supabase Session Pooler) for persistent cloud storage |

### Frontend

| Variable | Default | Purpose |
| --- | --- | --- |
| `VITE_API_BASE_URL` | `<YOUR_API_URL>` | Backend API base URL |

---

## Database Schema

SQLite database (`data/blind_evaluator.db`) managed via SQLAlchemy:

- **`students`**: `id`, `student_name`, `register_number`, `subject`
- **`evaluations`**: `id`, `register_number`, `question_no`, `section`, `marks`
- **`sessions`**: `id`, `register_number`, `current_question`, `total_marks`
- **`final_results`**: `id`, `register_number`, `total_marks`, `percentage`, `grade`, `section_a`, `section_b`, `section_c`, `evaluated_at`
- **`revaluation_audit`**: `id`, `register_number`, `question_no`, `old_marks`, `new_marks`, `reason`, `similarity`, `timestamp`

---

## Deployment

- **Frontend (Live — Vercel Free HTTPS)**: [https://blind-evaluator-v2-0.vercel.app](https://blind-evaluator-v2-0.vercel.app) (`frontend/`, build `npm run build`, output `dist`, env `VITE_API_BASE_URL`). HTTPS enables browser microphone access (`getUserMedia`).
- **Backend (Live — Hugging Face Spaces Free Tier)**: FastAPI wrapped with Gradio SDK (`app.py` at `/gradio`, `GRADIO_SSR_MODE=false`), `packages.txt` with `ffmpeg`, and Linux-safe `requirements.txt`.
- **Database (Live — Supabase Free PostgreSQL)**: Connected via `DATABASE_URL` secret (Session Pooler URI, IPv4-compatible) so all evaluations persist permanently across restarts. Tables auto-create on startup (`lifespan` in `backend/app.py`). Without `DATABASE_URL`, local SQLite is used automatically.
- **Audio**: Browser mic capture + upload works over HTTPS on any deployed backend; `sounddevice` and `pyttsx3` are lazy-loaded so Linux containers run cleanly. The frontend automatically falls back to browser Web Speech API when connected to a remote backend.
- **Self-Hosting Docker**: A `Dockerfile` (port `7860`) is also included for Docker-based hosts.

---

## License

Licensed under the [MIT License](LICENSE.md).

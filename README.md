# Blind Evaluator v2.0

An accessibility-first, voice-controlled answer sheet evaluation assistant designed for visually impaired teachers. It pairs a **FastAPI** backend, **SQLite** persistence, **Faster-Whisper** speech recognition, and a **React + TypeScript** dashboard so teachers can open answer sheets, compare student answers against keys, assign/revaluate marks, and export reports with voice or keyboard shortcuts.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111+-009688.svg)
![React](https://img.shields.io/badge/React-19-61DAFB.svg)
![TypeScript](https://img.shields.io/badge/TypeScript-6-3178C6.svg)
![SQLite](https://img.shields.io/badge/SQLite-SQLAlchemy-003B57.svg)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

---

## Key Features

- **Voice-Controlled Evaluation**: Browser microphone capture (`MediaRecorder`) uploaded to `/api/voice/command` and transcribed locally with **Faster-Whisper** (`int8` CPU). Also supports a standalone offline CLI assistant.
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
python -m uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
```

- API base URL: `http://localhost:8000`
- Interactive Swagger docs: `http://localhost:8000/docs`

### 3. Frontend Setup

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Create `frontend/.env` if you need to point at a different backend URL:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Open `http://localhost:5173` in your browser.

### 4. Standalone Voice Assistant (CLI Mode)

To run the terminal-only offline voice loop using your local microphone and desktop speakers:

```bash
venv\Scripts\activate
python -m backend.voice.local_voice_assistant
```

---

## API Endpoints

| Group | Method & Path | Description |
| --- | --- | --- |
| **Health** | `GET /`, `GET /health`, `GET /api/health` | Service status |
| **Students** | `GET /api/students`, `GET /api/students/{register_number}` | List or retrieve students |
| **Files** | `GET /api/files`, `POST /api/files/open` | List and open answer sheets |
| **Session** | `GET /api/session` | Active evaluation session state |
| **Evaluation** | `GET /api/evaluation/{register_number}` | Full question & mark listing |
| **Status** | `GET /api/evaluation/status/{register_number}` | Progress & active question |
| **Marks** | `POST /api/evaluation/marks` | Save or update question marks |
| **Attended** | `GET /api/attended/{register_number}` | Attended vs. skipped questions |
| **Answer Key** | `GET /api/answerkey/{subject}`, `POST /api/answerkey/check` | Load key & score answer |
| **Results** | `GET /api/result/{register_number}`, `POST /api/result/calculate/{register_number}` | Fetch or calculate Best-of-N result |
| **Revaluation** | `POST /api/revaluation/update`, `GET /api/revaluation/history/{register_number}` | Update marks with audit trail |
| **Voice** | `POST /api/voice/command`, `POST /api/text-command`, `POST /api/voice/start`, `POST /api/voice/stop` | Process voice/text commands |
| **TTS** | `POST /api/speak`, `POST /api/speak/stop` | Local backend speech control |
| **Exports** | `GET /api/export/excel/{register_number}`, `GET /api/export/pdf/{register_number}`, `GET /api/export/html/{register_number}` | Download Excel, PDF, or print view |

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
| `API_HOST` | `0.0.0.0` | Server bind host |
| `API_PORT` | `8000` | Server bind port |
| `ALLOWED_ORIGINS` | local dev origins | Comma-separated CORS origins for production (e.g. `https://your-app.vercel.app`) |

### Frontend

| Variable | Default | Purpose |
| --- | --- | --- |
| `VITE_API_BASE_URL` | `http://127.0.0.1:8000` | Backend API base URL |

---

## Database Schema

SQLite database (`data/blind_evaluator.db`) managed via SQLAlchemy:

- **`students`**: `id`, `student_name`, `register_number`, `subject`
- **`evaluations`**: `id`, `register_number`, `question_no`, `section`, `marks`
- **`sessions`**: `id`, `register_number`, `current_question`, `total_marks`
- **`final_results`**: `id`, `register_number`, `total_marks`, `percentage`, `grade`, `section_a`, `section_b`, `section_c`, `evaluated_at`
- **`revaluation_audit`**: `id`, `register_number`, `question_no`, `old_marks`, `new_marks`, `reason`, `similarity`, `timestamp`

---

## Deployment Notes

- **Frontend (Free HTTPS)**: Deploy `frontend/` to **Vercel** or **Netlify** (`npm run build`, output `dist`, set `VITE_API_BASE_URL`). HTTPS is required by browsers for microphone access (`getUserMedia`).
- **Backend (Free Tier Considerations)**:
  - **Faster-Whisper**: Loading `base` (`int8`) needs ~500 MB–1 GB RAM (plus FastAPI, pandas, PyMuPDF). **512 MB free tiers (like Render Free) are likely to OOM** unless you switch `MODEL_SIZE` to `"tiny"` or host on a **Hugging Face Space (Docker, 16 GB RAM CPU free tier)**.
  - **SQLite**: Free-tier containers have ephemeral filesystems, so SQLite resets on redeploy/restart. For persistent cloud data, migrate to a free managed Postgres DB (e.g., Supabase or Neon) via `DATABASE_URL`.
  - **Audio**: Browser mic capture + upload works over HTTPS on any deployed backend; `sounddevice` is lazy-loaded so Linux containers without PortAudio can still run. `pyttsx3` only speaks on local desktop hardware; the frontend automatically falls back to browser Web Speech API when connected to a remote backend.

---

## License

Licensed under the [MIT License](LICENSE.md).

# API Layer Overview

Summary of how the FastAPI REST layer bridges the Python backend engines (voice, parsing, evaluation, exports, SQLite) with the React + TypeScript frontend.

> For full request/response examples of every endpoint, see [API_DOCS.md](./API_DOCS.md) or the live Swagger UI at `<YOUR_API_URL>/docs`.

---

## Module Structure

```text
backend/
├── app.py                   # FastAPI app, CORS config, root health endpoints (2 routes)
├── main.py                  # Uvicorn launcher delegating to backend/app.py
├── config.py                # API_HOST, API_PORT, data paths & subject mark limits
└── api/
    ├── __init__.py
    ├── models.py            # Pydantic request/response schemas
    ├── routes.py            # Core REST, session, voice & TTS endpoints (22 routes)
    └── export_routes.py     # Excel, PDF & printable HTML export endpoints (3 routes)
```

**Total live endpoints:** **27**

---

## Endpoint Groups

| Group | Count | Routes |
| --- | --- | --- |
| **Health** | 3 | `GET /`, `GET /health`, `GET /api/health` |
| **Students** | 2 | `GET /api/students`, `GET /api/students/{register_number}` |
| **Files** | 2 | `GET /api/files`, `POST /api/files/open` |
| **Session** | 1 | `GET /api/session` |
| **Evaluation** | 3 | `GET /api/evaluation/{register_number}`, `GET /api/evaluation/status/{register_number}`, `POST /api/evaluation/marks` |
| **Attended** | 1 | `GET /api/attended/{register_number}` |
| **Answer Key** | 2 | `GET /api/answerkey/{subject}`, `POST /api/answerkey/check` |
| **Results** | 2 | `GET /api/result/{register_number}`, `POST /api/result/calculate/{register_number}` |
| **Revaluation** | 2 | `POST /api/revaluation/update`, `GET /api/revaluation/history/{register_number}` |
| **Voice & Commands** | 4 | `POST /api/voice/command`, `POST /api/text-command`, `POST /api/voice/start`, `POST /api/voice/stop` |
| **TTS** | 2 | `POST /api/speak`, `POST /api/speak/stop` |
| **Exports** | 3 | `GET /api/export/excel/{register_number}`, `GET /api/export/pdf/{register_number}`, `GET /api/export/html/{register_number}` |

---

## Database Service Layer

Routes interact with SQLite exclusively through `backend/db/db_service.py` (which manages `SessionLocal()` creation, rollback on error, and `db.close()` in `finally` blocks):

- `get_student_from_db`, `get_all_students_from_db`, `save_student_to_db`
- `load_evaluations_from_db`, `save_marks_to_db`
- `load_session_from_db`, `save_session_to_db`
- `get_final_result_from_db`, `save_final_result_to_db`
- `get_revaluation_history_from_db`, `save_revaluation_audit_to_db`

---

## Key Capabilities

- **CORS Configuration**: Reads comma-separated `ALLOWED_ORIGINS` env var; defaults to local dev origins (without mixing wildcard `*` and `allow_credentials=True`).
- **Validation**: Pydantic v2 schemas in `backend/api/models.py` plus per-question mark cap checks.
- **Voice Pipeline**: Browser `MediaRecorder` uploads `.webm` audio to `POST /api/voice/command`, transcribed with Faster-Whisper (`base`, CPU `int8`), normalized with word-boundary fixes, intent-matched with RapidFuzz, and executed via `action_engine.py`.
- **Cloud-Safe Audio Imports**: `sounddevice` is lazy-loaded inside `listen()` so Linux containers without PortAudio can still start FastAPI and handle uploaded audio.
- **Report Generation**: In-memory Excel (`pandas` + `openpyxl`), PDF (`reportlab`), and printable HTML streaming responses.
- **Removed Legacy Routes**: Old prototype route files in `archive/legacy_routes/` have been removed; only `backend/api/` is active.

---

## Technology Stack

| Component | Technology |
| --- | --- |
| Framework | FastAPI 0.111+ |
| Server | Uvicorn 0.30+ |
| Validation | Pydantic v2 |
| Database | SQLite + SQLAlchemy 2.0+ |
| Speech-to-Text | Faster-Whisper 1.0+ |
| Text-to-Speech | `pyttsx3` (local desktop) + Web Speech API fallback (browser) |
| Documentation | Swagger UI & ReDoc (OpenAPI 3.1) |

---

## Quick Start

```bash
# 1. Start the API server
python -m uvicorn backend.app:app --reload --host <YOUR_HOST> --port <YOUR_PORT>

# 2. Open interactive docs
# <YOUR_API_URL>/docs
# <YOUR_API_URL>/redoc
# <YOUR_API_URL>/openapi.json

# 3. Optional standalone CLI voice assistant
python -m backend.voice.local_voice_assistant
```

---

## Project Status

All core phases (1–13) are implemented: backend API layer (27 endpoints), React 19 + TypeScript + Tailwind CSS dashboard, Excel/PDF/HTML exports, session recovery, and revaluation audit trail.

## License

Licensed under the **MIT License** (see [LICENSE.md](../LICENSE.md)).

# Blind Evaluator V2.0 — Local & Self-Hosted Deployment Guide

Guide for installing, configuring, running, and troubleshooting **Blind Evaluator V2.0** locally or on your own server.

> For free cloud hosting (Vercel + Hugging Face Spaces Docker), see [CLOUD_DEPLOYMENT.md](./CLOUD_DEPLOYMENT.md).

---

## System Requirements

### Minimum

- **OS**: Windows 10/11, macOS 10.15+, or Ubuntu 20.04+
- **CPU**: 4 cores
- **RAM**: 8 GB (for smooth Faster-Whisper transcription)
- **Storage**: 2 GB free space
- **Python**: 3.10+
- **Node.js**: 18+ and npm
- **Microphone**: Optional (required only for voice input; text commands & keyboard shortcuts work without one)

### Recommended

- **CPU**: 8 cores
- **RAM**: 16 GB
- **Python**: 3.11+
- **Node.js**: 20+

---

## Installation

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

*(First transcription downloads Faster-Whisper `base` weights (~140 MB) to your local cache.)*

### 3. Frontend Setup

```bash
cd frontend
npm install
cd ..
```

### 4. Database Initialization

Only needed if `data/blind_evaluator.db` does not exist yet:

```bash
python -m backend.db.init_db
```

### 5. Data Directories

These directories hold sample answer sheets, answer keys, and outputs (`backend/config.py` resolves them automatically relative to the repo root):

- `data/answer_sheets/` — student papers (`.txt`, `.pdf`, `.docx`)
- `data/answer_keys/` — subject answer key `.txt` files
- `data/outputs/` — optional output folder

---

## Configuration (Environment Variables Actually Read by Code)

### Backend

| Variable | Default | Where Read | Purpose |
| --- | --- | --- | --- |
| `API_HOST` | `<YOUR_HOST>` | `backend/config.py` | Bind host for Uvicorn |
| `API_PORT` | `<YOUR_PORT>` | `backend/config.py` | Bind port for Uvicorn |
| `ALLOWED_ORIGINS` | local dev origins | `backend/app.py` | Comma-separated CORS origins (e.g. `https://your-app.vercel.app`) |

*(Note: `MODEL_SIZE`, `LISTEN_DURATION`, and `MICROPHONE_DEVICE_INDEX` are configured directly inside `backend/voice/speech_to_text.py`. The SQLite path is configured in `backend/db/database.py` as `data/blind_evaluator.db`.)*

### Frontend (`frontend/.env`)

```env
VITE_API_BASE_URL=<YOUR_API_URL>
```

---

## Running the System

### 1. Start the Backend API Server

```bash
python -m uvicorn backend.app:app --reload --host <YOUR_HOST> --port <YOUR_PORT>
```

### 2. Start the Frontend Console (Second Terminal)

```bash
cd frontend
npm run dev
```

Open `http://localhost:<FRONTEND_PORT>` in your browser.

### 3. Optional: Standalone Voice Assistant (CLI Mode)

Uses your local microphone (`sounddevice`) and desktop speakers (`pyttsx3`):

```bash
python -m backend.voice.local_voice_assistant
```

*(Note: Legacy `.bat` and `.ps1` launcher scripts were removed; run the commands above directly.)*

---

## Production Build & Self-Hosting

### Frontend Build

```bash
cd frontend
npm run build
# Output written to frontend/dist/
```

### Backend With Gunicorn (Linux)

```bash
pip install gunicorn
gunicorn -w 1 -k uvicorn.workers.UvicornWorker backend.app:app --bind <YOUR_HOST>:<YOUR_PORT>
```

*(Use `-w 1` because evaluation `session` state is stored in memory and each worker would load its own Faster-Whisper model.)*

### Docker Example

```dockerfile
FROM python:3.11-slim

WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "backend.app:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## Quick Verification

```bash
# Check backend health
curl <YOUR_API_URL>/health

# List discovered answer sheets
curl <YOUR_API_URL>/api/files

# Run text command
curl -X POST <YOUR_API_URL>/api/text-command \
  -H "Content-Type: application/json" \
  -d '{"command": "status"}'
```

Or open `<YOUR_API_URL>/docs` in a browser to test all **27 endpoints** interactively.

---

## Troubleshooting

### Microphone Not Detected (CLI Mode)

```bash
# List audio devices
python -c "import sounddevice; print(sounddevice.query_devices())"
```

Update `MICROPHONE_DEVICE_INDEX` in `backend/voice/speech_to_text.py` to match your headset/microphone index.

### Database Reset

```bash
# Remove existing SQLite file and recreate tables (loses saved evaluations!)
rm data/blind_evaluator.db
python -m backend.db.init_db
```

### Port Already in Use (Windows)

```powershell
netstat -ano | findstr :<YOUR_PORT>
taskkill /PID <PID> /F
```

### Missing Browser Speech Audio

- Over HTTPS or remote backends, `VoiceContext.tsx` automatically falls back to `window.speechSynthesis`. Ensure your browser tab is not muted and check system audio output.

---

## Security Considerations

- **Local by default**: SQLite and Faster-Whisper run on your machine with no external API keys required.
- **CORS**: Set `ALLOWED_ORIGINS` explicitly in production.
- **Backups**: Back up `data/blind_evaluator.db` regularly (it is gitignored so student data is never committed).
- **No built-in auth**: Intended for local/demo use; add authentication before storing real student records on a public server.

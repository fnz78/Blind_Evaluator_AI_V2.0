# Cloud Deployment Guide — Blind Evaluator V2.0

Practical guide to hosting **Blind Evaluator V2.0** on free cloud tiers with HTTPS (required by browsers for microphone access).

---

## Architecture Overview

- **Frontend**: React 19 + TypeScript + Vite → **Vercel** (or Netlify), free HTTPS subdomain
- **Backend**: FastAPI + Faster-Whisper + SQLite → **Hugging Face Spaces (Docker, CPU Basic)** *(recommended free option with 16 GB RAM)*
- **Voice Input**: Browser `MediaRecorder` (`getUserMedia`) uploads `.webm` audio over HTTPS to the backend (`POST /api/voice/command`)
- **Voice Output**: Automatically falls back to browser **Web Speech API (`window.speechSynthesis`)** when `VITE_API_BASE_URL` points to a remote backend

---

## Important Free-Tier Realities

| Component | Caveat | Recommendation |
| --- | --- | --- |
| **Faster-Whisper RAM** | `base` (`int8`) + FastAPI + `pandas` + PyMuPDF needs ~500 MB–1 GB RAM. **Render Free (512 MB)** is likely to hit Out-Of-Memory (OOM). | Use **Hugging Face Spaces (Docker, CPU Basic: free 2 vCPU / 16 GB RAM)** — or change `MODEL_SIZE = "tiny"` in `backend/voice/speech_to_text.py` if testing on a 512 MB host. |
| **SQLite Persistence** | Free cloud containers have ephemeral filesystems — changes written to `data/blind_evaluator.db` reset on restart/redeploy. | Fine for a **live resume demo** with sample sheets. For permanent storage, migrate `backend/db/database.py` to read a managed Postgres `DATABASE_URL` (e.g., Supabase or Neon). |
| **Server-Side Audio** | Linux cloud servers lack Windows SAPI5 and PortAudio hardware. | Already handled: `sounddevice` is lazy-loaded inside `listen()`, `pyttsx3` has a fallback, and the frontend switches to browser Web Speech API remotely. |
| **CORS** | Production frontend origin must be allowed explicitly. | Set `ALLOWED_ORIGINS` on the backend to your exact Vercel URL (no trailing slash). |

---

## Step 1: Deploy Backend (Recommended: Hugging Face Spaces with Docker)

1. Create a free account on [Hugging Face](https://huggingface.co) and click **New Space**.
2. Choose:
   - **SDK**: `Docker` (Blank)
   - **Hardware**: `CPU basic` (free, 16 GB RAM)
3. Add a `Dockerfile` exposing port `7860` (Hugging Face Spaces default):

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# ffmpeg is helpful for decoding browser .webm audio uploads
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV API_HOST=0.0.0.0
ENV API_PORT=7860

CMD ["uvicorn", "backend.app:app", "--host", "0.0.0.0", "--port", "7860"]
```

4. In Space **Settings → Variables and secrets**, set:
   - `ALLOWED_ORIGINS` = `https://<your-frontend-app>.vercel.app`
5. Once built, copy your Space's public HTTPS URL (e.g., `https://<user>-<space>.hf.space`).

### Alternative: Render.com (Using Existing `Procfile`)

Your repo includes a `Procfile`:

```text
web: uvicorn backend.app:app --host 0.0.0.0 --port $PORT
```

- Works with Python web services on Render (`pip install -r requirements.txt`), **but note the 512 MB RAM limit on Free tier** when loading Faster-Whisper.
- Set `ALLOWED_ORIGINS` to your Vercel URL in Render's environment settings.

---

## Step 2: Deploy Frontend to Vercel (Free HTTPS)

1. Sign in to [Vercel](https://vercel.com) and click **Add New → Project**.
2. Import your GitHub repository (`fnz78/Blind_Evaluator_V2.0`).
3. Configure:
   - **Framework Preset**: `Vite`
   - **Root Directory**: `frontend`
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`
4. Add Environment Variable:
   - `VITE_API_BASE_URL` = `<YOUR_BACKEND_HTTPS_URL>` (no trailing slash)
5. Click **Deploy**. `frontend/vercel.json` is already configured for SPA client-side routing.

---

## Verification Checklist

- [x] `frontend/vercel.json` configured for SPA routing on Vercel.
- [x] `Procfile` present for PaaS container execution.
- [x] `sounddevice` lazy-loaded in `backend/voice/speech_to_text.py` for Linux cloud compatibility.
- [x] `ALLOWED_ORIGINS` env var supported in `backend/app.py` (no wildcard `*` with credentials).
- [x] Browser Web Speech API TTS fallback added in `frontend/src/contexts/VoiceContext.tsx`.
- [ ] Add `Dockerfile` when deploying to Hugging Face Spaces.
- [ ] Test HTTPS microphone upload (`POST /api/voice/command`) against the deployed backend.
- [ ] Verify Excel/PDF/HTML export downloads from the live frontend.

*(Note: Previously referenced `start.bat` and `.ps1` launcher scripts were removed; use the manual commands in [README.md](../README.md).)*

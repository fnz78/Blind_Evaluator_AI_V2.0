# 🌐 Web Cloud Deployment Guide: Blind Evaluator AI

Follow these step-by-step instructions to host **Blind Evaluator AI** on the cloud for free, so you can share live resume links with recruiters and showcase your project anywhere!

---

## 🏗️ Architecture Overview

* **Frontend**: React 19 + TypeScript + Vite hosted on **Vercel** (Free Tier)
* **Backend**: FastAPI + Faster-Whisper + SQLite hosted on **Render.com** (Free Web Service)

---

## 📍 Step 1: Deploy Backend to Render.com (Free)

1. **Sign up / Log in** to [Render.com](https://render.com).
2. Click **New +** → **Web Service**.
3. Connect your GitHub Repository (`Blind_evaluator_v2.0`).
4. Configure the Web Service settings:
   * **Name**: `blind-evaluator-backend`
   * **Region**: Select your nearest region
   * **Branch**: `main` (or `master`)
   * **Root Directory**: Leave blank (Project Root)
   * **Environment**: `Python 3`
   * **Build Command**: `pip install -r requirements.txt`
   * **Start Command**: `uvicorn backend.app:app --host 0.0.0.0 --port $PORT`
5. Click **Create Web Service**.
6. Once deployed, copy your Backend URL (e.g. `https://blind-evaluator-backend.onrender.com`).

---

## 📍 Step 2: Deploy Frontend to Vercel (Free)

1. **Sign up / Log in** to [Vercel.com](https://vercel.com).
2. Click **Add New...** → **Project**.
3. Import your GitHub Repository (`Blind_evaluator_v2.0`).
4. Configure Framework Preset & Directories:
   * **Framework Preset**: `Vite`
   * **Root Directory**: Select `frontend`
5. Environment Variables:
   * Add Key: `VITE_API_BASE_URL`
   * Value: `https://blind-evaluator-backend.onrender.com` (Your Render Backend URL from Step 1)
6. Click **Deploy**.
7. Vercel will build your React application and generate your live resume link (e.g. `https://blind-evaluator.vercel.app`)!

---

## 🎯 Verification Checklist

- [x] `start.bat` created for instant local demonstration during live interviews.
- [x] `frontend/vercel.json` configured for SPA client-side routing on Vercel.
- [x] `Procfile` created for Render backend container execution.
- [x] TTS engine updated with cross-platform fallback for Linux cloud hosting.

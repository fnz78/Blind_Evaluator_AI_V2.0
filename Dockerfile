# Blind Evaluator V2.0 — Backend Dockerfile (Hugging Face Spaces / Docker hosts)
FROM python:3.11-slim

# Set writable temp/cache dirs for Hugging Face Spaces non-root user (UID 1000)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HF_HOME=/tmp/huggingface \
    XDG_CACHE_HOME=/tmp/.cache \
    API_HOST=0.0.0.0 \
    API_PORT=7860

WORKDIR /app

# Install ffmpeg so Faster-Whisper can decode uploaded browser .webm audio
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies first (better Docker layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend source and sample answer sheets / answer keys
COPY backend ./backend
COPY data/answer_keys ./data/answer_keys
COPY data/answer_sheets ./data/answer_sheets

# Ensure writable data directory and non-root user (required by Hugging Face Spaces)
RUN mkdir -p /app/data/outputs /tmp/huggingface /tmp/.cache \
    && useradd -m -u 1000 appuser \
    && chown -R appuser:appuser /app /tmp/huggingface /tmp/.cache

USER appuser

EXPOSE 7860

CMD ["uvicorn", "backend.app:app", "--host", "0.0.0.0", "--port", "7860"]

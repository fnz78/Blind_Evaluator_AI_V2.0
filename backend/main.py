# backend/main.py
"""
Blind Evaluator AI - Unified Server Entry Point
Delegates directly to backend/app.py to ensure consistent routing configurations
and prevent duplicate legacy endpoint registrations.
"""
import uvicorn
from backend.app import app
from backend.config import API_HOST, API_PORT

if __name__ == "__main__":
    print("Starting Unified Blind Evaluator AI Server via main.py...")
    uvicorn.run(
        "backend.app:app",
        host=API_HOST,
        port=API_PORT,
        reload=True,
        log_level="info"
    )
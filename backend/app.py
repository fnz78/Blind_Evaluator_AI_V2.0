"""
FastAPI Application - Main Entry Point
Blind Evaluator  Backend Server
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from datetime import datetime
import os

from backend.api.routes import router
from backend.api.export_routes import router as export_router
from backend.config import API_HOST, API_PORT
from backend.db.database import Base, engine
import backend.db.models  # noqa: F401  (register ORM tables before create_all)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Ensure all database tables exist on startup (works for SQLite & Supabase Postgres)."""
    try:
        Base.metadata.create_all(bind=engine)
    except Exception as exc:
        print(f"Warning: could not auto-create database tables on startup: {exc}")
    yield


# ============================================
# CREATE FASTAPI APP
# ============================================

app = FastAPI(
    title="Blind Evaluator API",
    description="Voice-Controlled Evaluation System for Blind Teachers",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# ============================================
# CORS MIDDLEWARE
# ============================================

default_origins = [
    "http://localhost:5173",
    "http://localhost:3000",
    "http://localhost:8000",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:3000",
]
env_origins = os.getenv("ALLOWED_ORIGINS", "")
allowed_origins = (
    [origin.strip() for origin in env_origins.split(",") if origin.strip()]
    if env_origins
    else default_origins
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================
# REGISTER ROUTES
# ============================================

app.include_router(router, prefix="/api")
app.include_router(export_router, prefix="/api")

# ============================================
# HEALTH CHECK
# ============================================

@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - API health check"""
    return {
        "status": "online",
        "service": "Blind Evaluator",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "docs": "/docs"
    }

@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check"""
    # Check if files directory exists
    from backend.config import ANSWER_SHEET_DIR
    files_available = 0
    if os.path.exists(ANSWER_SHEET_DIR):
        files_available = len([f for f in os.listdir(ANSWER_SHEET_DIR) 
                               if os.path.isfile(os.path.join(ANSWER_SHEET_DIR, f))])
    
    return {
        "status": "healthy",
        "service": "Blind Evaluator",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "database_connected": True,
        "files_available": files_available
    }

# ============================================
# GLOBAL ERROR HANDLERS
# ============================================

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Handle all unhandled exceptions"""
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": str(exc),
            "message": "Internal server error occurred"
        }
    )

# ============================================
# RUN SERVER (if executed directly)
# ============================================

if __name__ == "__main__":
    print(f" Starting Blind Evaluator  Server...")
    print(f"API Docs: http://localhost:{API_PORT}/docs")
    print(f" CORS Enabled for development")
    
    uvicorn.run(
        "backend.app:app",
        host=API_HOST,
        port=API_PORT,
        reload=True,
        log_level="info"
    )
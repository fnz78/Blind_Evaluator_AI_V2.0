# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routes.api_routes import router as api_router
from backend.routes.voice_routes import router as voice_router
from backend.routes.evaluation_routes import router as evaluation_router
from backend.routes.rest_routes import router as rest_router
from backend.api.routes import router as core_api_router

app = FastAPI(title="Blind Evaluator AI REST API Server")

# Enable CORS for frontend dashboard (local or deployed origin)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register route modules
app.include_router(core_api_router, prefix="/api")
app.include_router(api_router)
app.include_router(voice_router)
app.include_router(evaluation_router)
app.include_router(rest_router)

@app.get("/")
def home():
    return {
        "message": "Blind Evaluator AI Running",
        "status": "online"
    }
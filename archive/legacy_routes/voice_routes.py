from fastapi import APIRouter

from backend.services.voice_service import process_command

router = APIRouter()

@router.get("/voice-command")

def voice_command():

    process_command()

    return {

        "message":
        "Voice command processed"
    }
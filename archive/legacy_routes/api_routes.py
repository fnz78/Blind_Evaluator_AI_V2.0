from fastapi import APIRouter

from backend.services.voice_service import process_command

router = APIRouter()

@router.get("/process-command/{command}")

def process(command: str):

    response = process_command(command)

    return {

        "response": response
    }
# backend/routes/evaluation_routes.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.db.database import SessionLocal
from backend.db.crud import save_evaluation as db_save_evaluation

router = APIRouter()

class EvaluationCreate(BaseModel):
    register_number: str
    question_no: str
    section: str
    marks: int

@router.post("/save-evaluation")
def save_evaluation(payload: EvaluationCreate):
    db = SessionLocal()
    try:
        db_save_evaluation(
            db=db,
            register_number=payload.register_number,
            question_no=payload.question_no,
            section=payload.section,
            marks=payload.marks
        )
        return {"message": "Saved"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

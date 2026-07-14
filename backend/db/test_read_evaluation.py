from backend.db.database import SessionLocal
from backend.db.models import Evaluation

db = SessionLocal()

rows = db.query(
    Evaluation
).all()

for row in rows:

    print(
        row.register_number,
        row.question_no,
        row.section,
        row.marks
    )
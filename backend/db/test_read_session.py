from backend.db.database import SessionLocal
from backend.db.models import SessionState

db = SessionLocal()

rows = db.query(
    SessionState
).all()

for row in rows:

    print(
        row.register_number,
        row.current_question,
        row.total_marks
    )
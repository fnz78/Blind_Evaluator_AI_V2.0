from backend.db.database import SessionLocal
from backend.db.crud import save_evaluation

db = SessionLocal()

save_evaluation(
    db,
    "MCA2026001",
    "A1",
    "A",
    3
)

print(
    "Evaluation Saved"
)


db.close()
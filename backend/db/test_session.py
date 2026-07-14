from backend.db.database import SessionLocal
from backend.db.crud import save_session

db = SessionLocal()

save_session(
    db,
    "MCA2026001",
    5,
    22
)

print(
    "Session Saved"
)
from backend.db.database import (
    SessionLocal
)

from backend.db.crud import (
    save_student
)

db = SessionLocal()

student = save_student(

    db,

    "Arun Kumar",

    "MCA2026001",

    "DATA STRUCTURES"

)

print(student.student_name)

db.close()
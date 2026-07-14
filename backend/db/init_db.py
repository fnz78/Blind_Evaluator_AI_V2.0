from backend.db.database import engine
from backend.db.models import Base

def create_tables():
    Base.metadata.create_all(bind=engine)
    print("Database Created Successfully")

create_tables()
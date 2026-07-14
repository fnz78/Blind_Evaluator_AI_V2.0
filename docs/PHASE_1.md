# PHASE 1 — PROJECT FOUNDATION & ENVIRONMENT SETUP
Blind Evaluator AI

## 1. Purpose
The purpose of Phase 1 is to build the core foundation of the Blind Evaluator AI system.

This phase prepares:
- development environment
- backend structure
- frontend structure
- database setup
- package management
- modular architecture
- accessibility-first workflow foundation

This phase ensures the entire project is scalable and maintainable before implementing AI, OCR, voice interaction, and evaluation logic.

## 2. Why This Phase Exists
Without a proper foundation:
❌ imports fail
❌ modules become messy
❌ voice system becomes unstable
❌ OCR integration becomes difficult
❌ FastAPI routes break
❌ SQLite connections become confusing
❌ future deployment becomes hard

This phase creates a professional architecture so every upcoming phase connects correctly.

## 3. Architecture Diagram
```text
BLIND TEACHER
      ↓
Frontend Webpage
      ↓
Voice Interface
      ↓
Session Engine
      ↓
FastAPI Backend
      ↓
SQLite Database
      ↓
Future Modules:
OCR → Parser → Evaluation → n8n
```

## 4. Workflow Diagram
```text
Create Project Folder
        ↓
Create Python Virtual Environment
        ↓
Install Dependencies
        ↓
Create Backend Structure
        ↓
Create Frontend Structure
        ↓
Connect FastAPI
        ↓
Connect SQLite
        ↓
Run Development Server
        ↓
Verify System Working
```

## 5. Folder Structure
FINAL PHASE 1 STRUCTURE
```text
blind-evaluator/
│
├── backend/
│   ├── __init__.py
│   │
│   ├── api/
│   │   └── __init__.py
│   │
│   ├── routes/
│   │   └── __init__.py
│   │
│   ├── services/
│   │   └── __init__.py
│   │
│   ├── voice/
│   │   └── __init__.py
│   │
│   ├── parser/
│   │   └── __init__.py
│   │
│   ├── evaluator/
│   │   └── __init__.py
│   │
│   ├── ocr/
│   │   └── __init__.py
│   │
│   ├── db/
│   │   ├── __init__.py
│   │   ├── database.py
│   │   └── models.py
│   │
│   └── main.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
│
├── data/
│   ├── inbox/
│   ├── processed/
│   ├── answer_keys/
│   ├── reports/
│   └── temp/
│
├── models/
│   └── vosk-model/
│
├── workflows/
│   └── n8n/
│
├── tests/
│   └── __init__.py
│
├── requirements.txt
├── README.md
├── skills.md
└── .gitignore
```

## 6. Full Code

### STEP 1 — CREATE PROJECT
```bash
mkdir blind-evaluator
cd blind-evaluator
```

### STEP 2 — CREATE VENV
```bash
python -m venv venv
```

### STEP 3 — ACTIVATE VENV
Windows
```bash
venv\Scripts\activate
```
Expected: `(venv)` appears in terminal.

### STEP 4 — INSTALL DEPENDENCIES
```bash
pip install fastapi uvicorn
pip install sqlalchemy
pip install vosk
pip install pyttsx3
pip install pytesseract
pip install pymupdf
pip install pdf2image
pip install python-docx
pip install pillow
pip install pandas openpyxl
pip install rapidfuzz
pip install watchdog
pip install python-multipart
```

### STEP 5 — CREATE requirements.txt
```text
fastapi
uvicorn
sqlalchemy
vosk
pyttsx3
pytesseract
pymupdf
pdf2image
python-docx
pillow
pandas
openpyxl
rapidfuzz
watchdog
python-multipart
```

### STEP 6 — CREATE main.py
Location: `backend/main.py`
```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def root():
    return {
        "message": "Blind Evaluator AI Running"
    }
```

### STEP 7 — CREATE DATABASE FILE
Location: `backend/db/database.py`
```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base

DATABASE_URL = "sqlite:///./blind_evaluator.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()
```

### STEP 8 — CREATE models.py
Location: `backend/db/models.py`
```python
from sqlalchemy import Column, Integer, String
from backend.db.database import Base

class Evaluation(Base):
    __tablename__ = "evaluations"

    id = Column(Integer, primary_key=True, index=True)
    student_name = Column(String)
    subject = Column(String)
    total_marks = Column(Integer)
```

### STEP 9 — CONNECT DATABASE TO FASTAPI
Update: `backend/main.py`
```python
from fastapi import FastAPI
from backend.db.database import engine
from backend.db import models

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.get("/")
def root():
    return {
        "message": "Blind Evaluator AI Running"
    }
```

### STEP 10 — CREATE FRONTEND
Location: `frontend/index.html`
```html
<!DOCTYPE html>
<html>
<head>
    <title>Blind Evaluator AI</title>
</head>
<body>
    <h1>Blind Evaluator AI</h1>
    <button>Start Listening</button>
    <p>System Ready</p>
</body>
</html>
```

### STEP 11 — RUN SERVER
```bash
uvicorn backend.main:app --reload
```

### STEP 12 — OPEN BROWSER
`http://127.0.0.1:8000`
EXPECTED OUTPUT:
```json
{
  "message": "Blind Evaluator AI Running"
}
```

## 7. CPU Optimization Tips
| Optimization | Reason |
|---|---|
| Use Vosk small model | Lower RAM usage |
| Use SQLite | Lightweight database |
| Modular architecture | Faster debugging |
| Avoid OCR now | Prevent unnecessary CPU load |
| Use local processing | Offline performance |
| Separate modules | Prevent memory overload |

## 8. Testing Steps

### TEST 1 — VENV
Run: `python --version`
Expected: Python version visible

### TEST 2 — FASTAPI
Run: `uvicorn backend.main:app --reload`
Expected: Application startup complete

### TEST 3 — DATABASE
Check project folder: `blind_evaluator.db` exists.

### TEST 4 — FRONTEND
Open: `frontend/index.html`
Expected: webpage opens, button visible

### TEST 5 — API
Open: `http://127.0.0.1:8000/docs`
Expected: Swagger UI appears

## 9. Expected Output
After Phase 1:
✅ project structure ready
✅ venv working
✅ FastAPI running
✅ SQLite connected
✅ frontend created
✅ API accessible
✅ database generated
✅ modular architecture ready

## 10. Common Errors + Fixes
| Error | Cause | Fix |
|---|---|---|
| ModuleNotFoundError | Missing __init__.py | Add __init__.py |
| uvicorn not found | venv inactive | Activate venv |
| database locked | DB open elsewhere | Close SQLite Browser |
| No module named backend | wrong folder | run from root folder |
| Import error | incorrect path | use correct imports |
| sqlite thread error | missing thread arg | add check_same_thread=False |

## 11. Integration With Next Phase
Phase 1 prepares the system for:
**PHASE 2 — Voice Interface System**

Next phase will add:
```text
Frontend Voice Capture
        ↓
Vosk Speech Recognition
        ↓
Voice Command Processing
        ↓
Voice Response Engine
        ↓
Continuous Listening
```

Phase 2 directly connects with:
- FastAPI backend
- frontend webpage
- modular voice folder
- session engine structure

Everything built in Phase 1 becomes the base for future OCR, evaluation, answer key comparison, and automation modules.

## FINAL PHASE 1 FLOW
```text
Project Setup
      ↓
Virtual Environment
      ↓
Dependency Installation
      ↓
Backend Structure
      ↓
SQLite Connection
      ↓
FastAPI Server
      ↓
Frontend Setup
      ↓
Testing
      ↓
Ready For Voice Engine
```

You now have the official foundation phase of your Blind Evaluator AI system.

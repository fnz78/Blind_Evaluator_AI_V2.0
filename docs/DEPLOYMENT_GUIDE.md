# Blind Evaluator AI - Deployment Guide

## 📋 System Requirements

### Minimum Requirements

- **OS**: Windows 10/11, macOS 10.15+, Ubuntu 20.04+
- **CPU**: 4 cores (Intel i5 or equivalent)
- **RAM**: 8 GB
- **Storage**: 2 GB free space
- **Python**: 3.10 or higher
- **Node.js**: 18 or higher
- **Microphone**: Working microphone (built-in or external)

### Recommended Requirements

- **OS**: Windows 11 / Ubuntu 22.04
- **CPU**: 8 cores (Intel i7 or equivalent)
- **RAM**: 16 GB
- **Storage**: 5 GB free space
- **Python**: 3.11+
- **Node.js**: 20+

---

## 🚀 Installation Steps

### 1. Clone Repository

```bash
git clone https://github.com/fnz78/blind-evaluator_v2.0.git
cd blind-evaluator
```

### 2. Backend Setup

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux

# Install dependencies
pip install -r requirements.txt
```

### 3. Frontend Setup

```bash
cd frontend
npm install
cd ..
```

### 4. Database Setup

```bash
# Create database tables
python -c "from backend.db.database import Base, engine; Base.metadata.create_all(engine)"
```

### 5. Data Directories

```bash
# Create necessary directories
mkdir -p data/answer_sheets
mkdir -p data/answer_keys
mkdir -p data/outputs
```

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in root:

```env
# Database
DATABASE_URL=sqlite:///data/blind_evaluator.db

# API
API_HOST=0.0.0.0
API_PORT=8000

# Voice
MODEL_SIZE=base
LISTEN_DURATION=3.5

# Directories
ANSWER_SHEET_DIR=data/answer_sheets
ANSWER_KEY_DIR=data/answer_keys
OUTPUT_DIR=data/outputs
```

---

## 🏃 Running the System

### 1. Start Backend API Server

```bash
uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
```

### 2. Start Voice Assistant

```bash
python -m backend.voice.local_voice_assistant
```

### 3. Start Frontend (Optional)

```bash
cd frontend
npm run dev
```

### 4. Access the System

| Service            | URL                              |
| ------------------ | -------------------------------- |
| API Documentation  | `http://localhost:8000/docs`   |
| Frontend Dashboard | `http://localhost:5173`        |
| Health Check       | `http://localhost:8000/health` |

---

## 📊 Production Deployment

### Using Gunicorn (Linux)

```bash
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker backend.app:app
```

### Using Nginx as Reverse Proxy

**Nginx Config:**

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Frontend Build

```bash
cd frontend
npm run build
# Build output is in frontend/dist/
```

---

## 🧪 Testing

### Test API

```bash
# Health check
curl http://localhost:8000/health

# List files
curl http://localhost:8000/api/files

# Open file
curl -X POST http://localhost:8000/api/files/open \
  -H "Content-Type: application/json" \
  -d '{"filename": "student3.txt"}'
```

### Test Voice

```bash
python -m backend.voice.local_voice_assistant
# Then speak: "scan files", "open file 3", "next", "stop"
```

---

## 🐛 Troubleshooting

### Microphone Not Detected

```bash
# List available devices
python -c "import sounddevice; print(sounddevice.query_devices())"

# Test microphone
python -c "from backend.voice.speech_to_text import test_microphone; test_microphone()"
```

### Database Errors

```bash
# Recreate database
rm data/blind_evaluator.db
python -c "from backend.db.database import Base, engine; Base.metadata.create_all(engine)"
```

### Port Already in Use

```bash
# Kill process on port 8000
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Use different port
uvicorn backend.app:app --reload --host 0.0.0.0 --port 8001
```

---

## 📦 Docker Deployment (Optional)

### Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "backend.app:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Docker Compose

```yaml
version: '3.8'

services:
  backend:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./data:/app/data
    environment:
      - DATABASE_URL=sqlite:///app/data/blind_evaluator.db
```

---

## 🔒 Security Considerations

- **Offline Mode**: System runs completely offline by default
- **Local Storage**: All data stored locally
- **No External Access**: No internet calls by default
- **Audit Trail**: All changes logged
- **Data Backup**: Regular database backups recommended

---

## 📊 Monitoring

### Logs Location

```bash
# API logs
backend/logs/api.log

# Voice logs
backend/logs/voice.log

# Database logs
backend/logs/db.log
```

### Health Checks

```bash
# Check API health
curl http://localhost:8000/health

# Check database connection
curl http://localhost:8000/health
```

---

## ✅ Post-Deployment Checklist

- [ ] API server running
- [ ] Voice assistant running
- [ ] Database connected
- [ ] Microphone working
- [ ] File paths configured
- [ ] Answer key files present
- [ ] Test files in `answer_sheets/`
- [ ] Frontend accessible (if deployed)
- [ ] API documentation available
- [ ] Backup strategy in place

---

## 📞 Support

- **Documentation**: `docs/` folder
- **API Docs**: `http://localhost:8000/docs`
- **Issues**: GitHub Issues

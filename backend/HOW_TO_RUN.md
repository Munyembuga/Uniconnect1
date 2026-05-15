# 🚀 How to Run UniConnectAI Backend

> **Status**: Backend is currently starting! Check your terminal for server confirmation.

---

## ⚡ Quick Start (TL;DR)

**Your backend is auto-starting right now in a terminal!**

1. **Wait** → Watch terminal for: `Uvicorn running on http://0.0.0.0:8000`
2. **Test** → Open: http://localhost:8000/health
3. **Explore** → Go to: http://localhost:8000/docs (Swagger UI)

---

## 📋 Full Setup Instructions

### Step 1: Prerequisites
Ensure you have:
- ✅ Python 3.11 or 3.12 installed
- ✅ Windows/Mac/Linux
- ✅ 2GB+ free disk space (for ML dependencies)
- ✅ Internet connection

> Note: Python 3.14 is not a good fit for this backend right now because `asyncpg` and `pydantic-core` can fail to build from source on Windows.

### Step 2: Navigate to Backend Folder

```bash
cd "d:\Flutter Project\UniConnectAi\backend"
```

### Step 3: Create Virtual Environment

```bash
py -3.12 -m venv .venv
```

**On Windows:**
```bash
.venv\Scripts\activate
```

**On Mac/Linux:**
```bash
source .venv/bin/activate
```

### Step 4: Install Dependencies

Run this from the `backend` folder. If your prompt shows `D:\Flutter Project\UniConnectAi`, first run `cd backend`.

```bash
.venv\Scripts\python -m pip install -r requirements.txt
```

⏱️ **Time**: 3-10 minutes (first time only, large ML packages)

**What it installs** (20 packages):
- FastAPI & Uvicorn (web framework)
- SQLAlchemy & asyncpg (database)
- ChromaDB (vector database)
- Sentence-Transformers (embeddings)
- OpenAI & Google Gemini APIs
- PyPDF, python-docx, BeautifulSoup4 (document parsing)
- And more...

### Step 5: Start the Server

```bash
.venv\Scripts\python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**You should see**:
```
INFO:     Started server process [12345]
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

🎉 **Server is now running!**

---

## 🌐 Access Your API

### 1. Health Check
```
http://localhost:8000/health
```
Should return: `{"status":"ok"}`

### 2. Swagger UI (Interactive)
```
http://localhost:8000/docs
```
- Click any endpoint
- Click "Try it out"
- Fill in request data
- Click "Execute"
- See response

### 3. ReDoc (Alternative Docs)
```
http://localhost:8000/redoc
```

### 4. OpenAPI JSON
```
http://localhost:8000/openapi.json
```

---

## 🔄 Running Methods

### Method 1: Direct Command (Simplest)
```bash
cd "d:\Flutter Project\UniConnectAi\backend"
.venv\Scripts\activate
.venv\Scripts\python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Method 2: With Custom Port
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```
Then access: http://localhost:8001

### Method 3: Production Mode (No reload)
```bash
.venv\Scripts\python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Method 4: With Workers (Multi-core)
```bash
.venv\Scripts\python -m uvicorn app.main:app --workers 4 --host 0.0.0.0 --port 8000
```

### Method 5: Using Python Module
```bash
.venv\Scripts\python -m uvicorn app.main:app --reload
```

### Method 6: Docker (Container)
```bash
docker build -t uniconnectai-backend .
docker run -p 8000:8000 uniconnectai-backend
```

### Method 7: Docker Compose (With Database)
```bash
docker-compose up
```

---

## 📁 Project Structure

```
backend/
├── app/
│   ├── main.py           ← FastAPI application
│   ├── api/              ← All endpoints (5 routers)
│   ├── ai/               ← AI services (embedding, vector, llm)
│   ├── services/         ← Business logic (rag, document, etc)
│   ├── models/           ← Database models (7 tables)
│   ├── schemas/          ← Request/response validation
│   ├── core/             ← Config, security, logging
│   ├── db/               ← Database setup
│   └── middleware/       ← Rate limiting, error handling
├── .venv/               ← Virtual environment
├── chroma_db/           ← Vector database (auto-created)
├── uploads/             ← Document uploads (auto-created)
├── main.py              ← Entry point (symlink to app/main.py)
├── requirements.txt     ← All dependencies
├── .env                 ← Configuration
└── .env.example         ← Configuration template
```

---

## ⚙️ Configuration

### Environment Variables (.env)

Edit `d:\Flutter Project\UniConnectAi\backend\.env`:

```env
# Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/uniconnectai

# AI Services
OPENAI_API_KEY=sk-...your-key...
GEMINI_API_KEY=your-gemini-key...
AI_PROVIDER=openai

# JWT
SECRET_KEY=your-secret-key-here-minimum-32-chars

# Ports
PORT=8000

# Admin Default Password
DEFAULT_ADMIN_PASSWORD=admin123
```

### View Configuration
Check current settings:
```bash
cat .env
```

---

## 🧪 Testing the API

### Test 1: Health Check (Terminal)
```bash
curl http://localhost:8000/health
```

### Test 2: Register User (Terminal)
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Test123!"}'
```

### Test 3: Using Swagger (Browser)
1. Open: http://localhost:8000/docs
2. Find endpoint
3. Click "Try it out"
4. Enter data
5. Click "Execute"

### Test 4: All Endpoints in Sequence
Follow: [SWAGGER_TESTING_GUIDE.md](SWAGGER_TESTING_GUIDE.md)

---

## 🛑 Stopping the Server

### Method 1: In Terminal
Press: `Ctrl + C`

### Method 2: Docker
```bash
docker-compose down
```

### Method 3: Kill Process
```bash
# Find process
netstat -ano | findstr :8000

# Kill by PID (replace 12345)
taskkill /PID 12345 /F
```

---

## 🔧 Troubleshooting

### "Port 8000 already in use"
```bash
# Find what's using port 8000
netstat -ano | findstr :8000

# Use different port
uvicorn main:app --port 8001
```

### "Module not found"
```bash
# Activate venv
.venv\Scripts\activate

# Reinstall
cd backend
python -m pip install -r requirements.txt
```

### "Failed building wheel for asyncpg" or "pydantic-core"
```bash
# Check your Python version
python --version

# If it says 3.14, install Python 3.11 or 3.12, then recreate the venv with 3.12
rmdir .venv /s /q
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

### "Permission denied on .venv"
```bash
# Try with admin terminal
# Or delete and recreate
rmdir .venv /s /q
python -m venv .venv
```

### "PostgreSQL connection failed"
- Check if PostgreSQL is running
- Verify DATABASE_URL in .env
- For testing, use in-memory database

### "Slow performance"
- Sentence-Transformers model loads once (2-5 seconds)
- ChromaDB initializes on startup
- First request might be slow - normal behavior

### "Large file won't upload"
- Max file size is 10MB
- Supported: PDF, DOCX, TXT
- Check file size: `ls -lh filename`

---

## 📊 Server Startup Process

1. **Virtual Environment** → Activate `.venv`
2. **Dependencies** → Load all packages (first time: 5-10 min)
3. **Database** → Connect to PostgreSQL (or SQLite)
4. **ChromaDB** → Load vector database from `chroma_db/`
5. **Models** → Load Sentence Transformers (first time: 2-5 min)
6. **Server** → Start Uvicorn on port 8000

**Total Time**: 
- First run: 10-20 minutes (downloading, building)
- Subsequent runs: 5-10 seconds (everything cached)

---

## 📈 Performance Tips

### Speed Up Installation
```bash
# Skip optional dependencies
pip install -r requirements.txt --no-deps

# Use precompiled wheels (if available)
pip install --prefer-binary -r requirements.txt
```

### Speed Up Server Startup
```bash
# Pre-download models
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

# Warm up ChromaDB
# Just run server once to populate caches
```

### Production Optimization
```bash
# Run with gunicorn (WSGI) for production
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app.main:app
```

---

## 🔐 Production Checklist

Before deploying to production:

- [ ] Change DEFAULT_ADMIN_PASSWORD in .env
- [ ] Set SECRET_KEY to 32+ character random string
- [ ] Use strong OPENAI_API_KEY and GEMINI_API_KEY
- [ ] Set DATABASE_URL to production PostgreSQL
- [ ] Enable HTTPS/SSL certificates
- [ ] Set DEBUG=False
- [ ] Use environment-specific .env files
- [ ] Configure logging to file
- [ ] Set up monitoring/alerting
- [ ] Configure rate limiting per IP
- [ ] Enable CORS for your domain only
- [ ] Use Dockerfile for containerization

---

## 📚 Documentation Files

| File | Purpose |
|------|---------|
| [HOW_TO_RUN.md](HOW_TO_RUN.md) | You are here - Running guide |
| [API_DOCUMENTATION.md](API_DOCUMENTATION.md) | Complete API reference |
| [SWAGGER_TESTING_GUIDE.md](SWAGGER_TESTING_GUIDE.md) | Testing walkthrough |
| [API_TESTING_GUIDE.md](API_TESTING_GUIDE.md) | Curl & Postman examples |
| [QUICK_START.md](QUICK_START.md) | Quick reference |
| [README.md](README.md) | Project overview |
| [API_INDEX.md](API_INDEX.md) | Navigation guide |

---

## 🚀 Next Steps

1. ✅ Wait for server to start (watch terminal for Uvicorn message)
2. ✅ Open http://localhost:8000/health (verify it responds)
3. ✅ Go to http://localhost:8000/docs (Swagger UI)
4. ✅ Follow [SWAGGER_TESTING_GUIDE.md](SWAGGER_TESTING_GUIDE.md) (test all endpoints)
5. ✅ Check [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for reference

---

## 💡 Pro Tips

- **Save JWT tokens** after login (copy to clipboard)
- **Use Swagger "Authorize"** button to set token for all requests
- **Test error cases** (401, 403, 400) to understand behavior
- **Check rate limiting** (429 status code)
- **Monitor logs** in terminal during requests
- **Use --reload** in development (auto-restarts on code change)
- **Disable --reload** in production (better performance)

---

## 📞 Quick Reference Commands

| Task | Command |
|------|---------|
| Navigate to backend | `cd "d:\Flutter Project\UniConnectAi\backend"` |
| Activate venv | `.venv\Scripts\activate` |
| Create venv | `py -3.12 -m venv .venv` |
| Install packages | `python -m pip install -r requirements.txt` |
| Start server | `uvicorn app.main:app --reload` |
| Stop server | `Ctrl + C` |
| Access Swagger | http://localhost:8000/docs |
| Health check | http://localhost:8000/health |
| View config | `cat .env` |
| Check Python version | `python --version` |

---

## ✨ Success Criteria

Your server is running successfully when you see:

```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

Then:
- ✅ Open http://localhost:8000/health → Returns `{"status":"ok"}`
- ✅ Open http://localhost:8000/docs → Shows Swagger UI
- ✅ Can click endpoints and see documentation

---

**🎉 You're all set! Your FastAPI backend is running!**

**Next**: Open http://localhost:8000/docs and start testing!


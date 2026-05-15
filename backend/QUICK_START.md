# Quick Start - API Testing Checklist

## Installation Status
- Virtual environment: ✅ Created
- Pip install: ⏳ In progress (wait for completion)

## After Server Starts

### ✅ Step 1: Verify Server is Running
- Open browser: http://localhost:8000/health
- Should see: `{"status":"ok"}`

### ✅ Step 2: Open Swagger UI
- Go to: http://localhost:8000/docs
- This is your interactive testing interface

### ✅ Step 3: Follow Testing Sequences

Read: [SWAGGER_TESTING_GUIDE.md](SWAGGER_TESTING_GUIDE.md)

Or follow this quick flow:

```
1. POST /auth/register (admin) → Create admin user
2. POST /auth/register (student) → Create student user
3. POST /auth/login (admin) → Get token
4. POST /auth/login (student) → Get token
5. Click "Authorize" button → Paste admin token
6. POST /documents/upload → Upload sample file
7. Switch to student token
8. POST /chat/ask → Ask question
9. GET /chat/history → View conversation
10. Switch back to admin
11. GET /admin/unresolved → Check unresolved queue
12. POST /admin/respond → Answer question
13. GET /admin/analytics → View stats
```

---

## How to Use Swagger UI

### Finding Endpoints
- Scroll left sidebar
- Click endpoint name to expand
- Read description and parameters

### Testing an Endpoint
1. Click endpoint to expand
2. Click **"Try it out"** button (blue)
3. Fill in request body or parameters
4. Click **"Execute"** button (blue)
5. See response below

### Authorization
1. Click green **"Authorize"** button (top right)
2. Paste: `Bearer YOUR_TOKEN_HERE`
3. Click Authorize
4. All requests now include token automatically

### Sample File for Upload

Create `sample_faq.txt` with:
```
Q: What is the admission deadline?
A: The admission deadline is August 31st.

Q: What is tuition?
A: Annual tuition is $25,000.

Q: When does spring semester start?
A: Spring semester starts January 15th.
```

Save in backend folder. Then upload via `/documents/upload`.

---

## Expected Test Results

| Endpoint | Status | Role | Expected |
|----------|--------|------|----------|
| GET /health | 200 | - | `{"status":"ok"}` |
| POST /auth/register | 201 | - | User object |
| POST /auth/login | 200 | - | Access token |
| POST /chat/ask | 200 | student | Answer with confidence |
| GET /chat/history | 200 | student | List of Q&A |
| POST /documents/upload | 200 | admin | Document object |
| GET /admin/unresolved | 200 | admin | List unresolved |
| POST /admin/respond | 200 | admin | `{"message":"..."}` |
| GET /admin/analytics | 200 | admin | Stats |

---

## Troubleshooting

### "Can't connect to localhost:8000"
- Server not running yet (wait for pip install)
- Wrong port
- Use `http://localhost:8000/health` to test

### "Not authenticated" (401)
- No Authorization header set
- Token expired
- Click Authorize button and re-paste token

### "Admin access required" (403)
- Using student token on admin endpoint
- Switch to admin token in Authorize

### "Email already registered" (400)
- Register a new email address
- Change first part: `admin2@uni.com`, `student2@uni.com`

### File upload fails (400)
- File must be .pdf, .docx, or .txt
- File must be < 10MB
- Use sample_faq.txt above

### "Unable to fetch website content" (400)
- Website URL is invalid or unreachable
- Try: https://docs.python.org/

---

## Database Models Being Used

When you test, data is stored in:
- `users` → Your admin and student accounts
- `documents` → Uploaded files
- `document_chunks` → Text chunks from files
- `chat_messages` → Questions and AI answers
- `unresolved_questions` → Questions AI couldn't answer
- `faq_memory` → Admin responses (added after /admin/respond)
- `website_sources` → Scraped website URLs

All data persists in PostgreSQL (or SQLite fallback).

---

## Full Documentation Files

1. **README.md** - Project overview, setup, deployment
2. **API_TESTING_GUIDE.md** - Endpoint details and responses
3. **SWAGGER_TESTING_GUIDE.md** - Step-by-step Swagger walkthrough (THIS IS YOUR MAIN GUIDE)

---

## Test Example Workflow

### Register Admin
```
Request: POST /auth/register
Body:
{
  "email": "admin@uni.com",
  "full_name": "Admin User",
  "password": "StrongPass123",
  "role": "admin"
}

Response (201):
{
  "id": 1,
  "email": "admin@uni.com",
  "full_name": "Admin User",
  "role": "admin"
}
```

### Login Admin
```
Request: POST /auth/login
Body:
{
  "email": "admin@uni.com",
  "password": "StrongPass123"
}

Response (200):
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}

→ Copy access_token
```

### Ask Question (as Student)
```
Request: POST /chat/ask (with Student token)
Body:
{
  "question": "What is the admission deadline?"
}

Response (200):
{
  "answer": "The admission deadline is August 31st.",
  "confidence": 0.92,
  "source": "sample_faq.txt",
  "unresolved": false
}
```

---

## Next Steps

1. ✅ Wait for `pip install` to complete in terminal
2. ✅ Server will start automatically (or run: `uvicorn main:app --reload`)
3. ✅ Open http://localhost:8000/docs
4. ✅ Follow [SWAGGER_TESTING_GUIDE.md](SWAGGER_TESTING_GUIDE.md)
5. ✅ Test all endpoints sequentially
6. ✅ Verify responses match expected outputs

---

**ALL APIS ARE READY TO TEST!** 🚀

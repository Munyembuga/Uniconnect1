# UniConnectAI API Documentation and Testing Guide

## 1. Base Information

- Base URL (local): http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- OpenAPI JSON: http://localhost:8000/openapi.json
- Auth type: Bearer JWT

## 2. Implemented Endpoints (Verified)

### Health
- GET /health

### Auth
- POST /auth/register
- POST /auth/login

### Chat
- POST /chat/ask
- GET /chat/history?page=1&size=20

### Documents (Admin only)
- POST /documents/upload
- GET /documents?page=1&size=20
- DELETE /documents/{document_id}

### Website Sources (Admin only)
- POST /sources/website
- GET /sources/website

### Admin (Admin only)
- GET /admin/unresolved
- POST /admin/respond
- GET /admin/analytics

## 3. Data Models Used in API

### RegisterRequest
```json
{
  "email": "admin@uni.com",
  "full_name": "Admin User",
  "password": "StrongPass123",
  "role": "admin"
}
```

### LoginRequest
```json
{
  "email": "admin@uni.com",
  "password": "StrongPass123"
}
```

### AskRequest
```json
{
  "question": "What is the fee deadline for semester 2?"
}
```

### WebsiteSourceCreate
```json
{
  "url": "https://example.edu/faq"
}
```

### AdminRespondRequest
```json
{
  "unresolved_id": 1,
  "response": "Semester 2 fee deadline is September 15."
}
```

## 4. Full Test Flow (Recommended)

## Step 1: Start services

### Option A: Docker
```bash
docker compose up --build
```

### Option B: Local python
```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

## Step 2: Check health
```bash
curl -X GET "http://localhost:8000/health"
```
Expected:
```json
{"status":"ok"}
```

## Step 3: Create users

### Create admin
```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"admin@uni.com\",\"full_name\":\"Admin User\",\"password\":\"StrongPass123\",\"role\":\"admin\"}"
```

### Create student
```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"student@uni.com\",\"full_name\":\"Student User\",\"password\":\"StrongPass123\",\"role\":\"student\"}"
```

## Step 4: Login and capture JWT

### Admin login
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"admin@uni.com\",\"password\":\"StrongPass123\"}"
```
Save access_token as ADMIN_TOKEN.

### Student login
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"student@uni.com\",\"password\":\"StrongPass123\"}"
```
Save access_token as STUDENT_TOKEN.

## Step 5: Admin uploads knowledge

### Upload document (PDF/DOCX/TXT)
```bash
curl -X POST "http://localhost:8000/documents/upload" \
  -H "Authorization: Bearer ADMIN_TOKEN" \
  -F "file=@sample_faq.txt"
```

### List documents
```bash
curl -X GET "http://localhost:8000/documents?page=1&size=20" \
  -H "Authorization: Bearer ADMIN_TOKEN"
```

### Add website source
```bash
curl -X POST "http://localhost:8000/sources/website" \
  -H "Authorization: Bearer ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"url\":\"https://example.edu/faq\"}"
```

### List website sources
```bash
curl -X GET "http://localhost:8000/sources/website" \
  -H "Authorization: Bearer ADMIN_TOKEN"
```

## Step 6: Student asks questions

### Ask question
```bash
curl -X POST "http://localhost:8000/chat/ask" \
  -H "Authorization: Bearer STUDENT_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"question\":\"What is the semester 2 fee deadline?\"}"
```

Possible responses:
1. Grounded answer with confidence and source.
2. Fallback unresolved response:
```json
{
  "answer": "I couldn't find this information. Admin will review your question.",
  "confidence": 0.0,
  "source": null,
  "unresolved": true
}
```

### Chat history
```bash
curl -X GET "http://localhost:8000/chat/history?page=1&size=20" \
  -H "Authorization: Bearer STUDENT_TOKEN"
```

## Step 7: Admin handles unresolved queue

### List unresolved
```bash
curl -X GET "http://localhost:8000/admin/unresolved" \
  -H "Authorization: Bearer ADMIN_TOKEN"
```

### Respond unresolved
```bash
curl -X POST "http://localhost:8000/admin/respond" \
  -H "Authorization: Bearer ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"unresolved_id\":1,\"response\":\"The deadline is September 15.\"}"
```

### Get analytics
```bash
curl -X GET "http://localhost:8000/admin/analytics" \
  -H "Authorization: Bearer ADMIN_TOKEN"
```

## 5. Authorization Rules

- Student endpoints:
  - POST /chat/ask
  - GET /chat/history
- Admin-only endpoints:
  - POST /documents/upload
  - GET /documents
  - DELETE /documents/{id}
  - POST /sources/website
  - GET /sources/website
  - GET /admin/unresolved
  - POST /admin/respond
  - GET /admin/analytics

## 6. Error Codes You Should Expect

- 400: validation/business errors (duplicate email, bad file type, website fetch failed)
- 401: invalid or missing JWT
- 403: user is not admin on admin endpoints
- 404: missing document or unresolved question
- 429: rate limit exceeded
- 500: unexpected server error

## 7. Swagger Testing Tips

- Open /docs
- Use register and login first
- Copy access_token from login response
- Click Authorize and paste: Bearer <your_token>
- Test protected endpoints

## 8. Postman Collection Structure

Create folders:
- Auth
- Chat
- Documents
- Website Sources
- Admin

Use collection variables:
- base_url = http://localhost:8000
- admin_token
- student_token

Set Authorization header for protected routes:
- Key: Authorization
- Value: Bearer {{admin_token}} or Bearer {{student_token}}

## 9. Current Status Summary

- All required endpoints are created and wired.
- Role protection is active.
- Pagination exists on documents and chat history.
- RAG unresolved fallback and admin memory indexing are active.
- Swagger is enabled for interactive testing.

# UniConnectAI API - Complete Documentation & Testing Guide

**Status**: ✅ All APIs are implemented and ready to test
**When ready**: Open http://localhost:8000/docs in browser

---

## 📋 Table of Contents

1. API Endpoints Overview
2. Testing Instructions (Swagger UI)
3. Complete API Reference
4. Error Codes & Handling
5. Testing Examples

---

## 🔍 API Endpoints Overview

### Public Endpoints (No Authentication Required)
- `GET /health` - Check API status
- `POST /auth/register` - Create new user
- `POST /auth/login` - Get JWT token

### Student Endpoints (JWT Required, Role = student)
- `POST /chat/ask` - Ask a question to AI
- `GET /chat/history` - Get conversation history

### Admin Endpoints (JWT Required, Role = admin)
- `POST /documents/upload` - Upload knowledge document
- `GET /documents` - List uploaded documents
- `DELETE /documents/{id}` - Delete a document
- `POST /sources/website` - Add website as knowledge source
- `GET /sources/website` - List website sources
- `GET /admin/unresolved` - View unanswered questions
- `POST /admin/respond` - Provide answer to unanswered question
- `GET /admin/analytics` - View system analytics

**Total: 13 endpoints**

---

## 🧪 How to Test Using Swagger UI

### Prerequisites
✅ Backend running on http://localhost:8000
✅ Browser with internet access

### Step 1: Access Swagger UI
- Open: http://localhost:8000/docs
- You'll see interactive API documentation
- All endpoints listed on left sidebar

### Step 2: Complete Testing Flow

#### 1️⃣ Check Health (No auth needed)
```
GET /health

Expected: {"status":"ok"}
Status: 200
```

#### 2️⃣ Register Users
```
POST /auth/register

Request Body:
{
  "email": "admin@uni.com",
  "full_name": "Admin User",
  "password": "StrongPass123",
  "role": "admin"
}

Expected Response:
{
  "id": 1,
  "email": "admin@uni.com",
  "full_name": "Admin User",
  "role": "admin"
}
Status: 201

Repeat for student: "student@uni.com", role: "student"
```

#### 3️⃣ Login Both Users
```
POST /auth/login

Request Body:
{
  "email": "admin@uni.com",
  "password": "StrongPass123"
}

Expected Response:
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
Status: 200

⚠️ SAVE THIS TOKEN - you'll need it!
```

#### 4️⃣ Authorize Swagger (IMPORTANT!)
- Click green **"Authorize"** button (top right)
- Paste: `Bearer YOUR_TOKEN_HERE`
- Click "Authorize" in modal
- Click "Close"
- Now all requests will use this token!

#### 5️⃣ Upload Knowledge (Admin)
```
POST /documents/upload

Create sample file: sample_faq.txt
Content:
Q: What is admission deadline?
A: August 31st

Q: Tuition cost?
A: $25,000 per year

Then upload the file

Expected Response:
{
  "id": 1,
  "filename": "sample_faq.txt",
  "file_type": "txt",
  "source_type": "upload",
  "created_at": "2024-05-12T..."
}
Status: 200
```

#### 6️⃣ List Documents (Admin)
```
GET /documents?page=1&size=20

Expected Response:
[
  {
    "id": 1,
    "filename": "sample_faq.txt",
    "file_type": "txt",
    "source_type": "upload",
    "created_at": "..."
  }
]
Status: 200
```

#### 7️⃣ Add Website Source (Admin)
```
POST /sources/website

Request Body:
{
  "url": "https://example.edu/faq"
}

Expected Response:
{
  "id": 1,
  "url": "https://example.edu/faq",
  "status": "indexed",
  "created_at": "..."
}
Status: 200
```

#### 8️⃣ Switch to Student Token
- Click Authorize button again
- Clear previous token
- Paste student token
- Click "Authorize" → "Close"

#### 9️⃣ Ask a Question (Student)
```
POST /chat/ask

Request Body:
{
  "question": "What is the admission deadline?"
}

Expected Response A (if found):
{
  "answer": "August 31st",
  "confidence": 0.87,
  "source": "sample_faq.txt",
  "unresolved": false
}

Expected Response B (if not found):
{
  "answer": "I couldn't find this information. Admin will review your question.",
  "confidence": 0.0,
  "source": null,
  "unresolved": true
}

Status: 200
```

#### 🔟 Get Chat History (Student)
```
GET /chat/history?page=1&size=20

Expected Response:
[
  {
    "id": 1,
    "question": "What is the admission deadline?",
    "answer": "August 31st",
    "confidence": 0.87,
    "source": "sample_faq.txt",
    "created_at": "..."
  }
]
Status: 200
```

#### 1️⃣1️⃣ Switch Back to Admin Token
- Click Authorize
- Paste admin token

#### 1️⃣2️⃣ View Unresolved Questions (Admin)
```
GET /admin/unresolved

Expected Response:
[
  {
    "id": 1,
    "user_id": 2,
    "question": "Unknown question",
    "status": "pending",
    "admin_response": null,
    "created_at": "..."
  }
]
Status: 200
```

#### 1️⃣3️⃣ Respond to Unresolved (Admin)
```
POST /admin/respond

Request Body:
{
  "unresolved_id": 1,
  "response": "This is the answer to your question."
}

Expected Response:
{
  "message": "Response saved and indexed"
}
Status: 200

✨ This response is now added to FAQ memory!
```

#### 1️⃣4️⃣ View Analytics (Admin)
```
GET /admin/analytics

Expected Response:
{
  "total_users": 2,
  "total_documents": 1,
  "total_questions": 1,
  "unresolved_questions": 0
}
Status: 200
```

---

## 📖 Complete API Reference

### Authentication

#### POST /auth/register
- **Description**: Create a new user account
- **Auth**: None
- **Body**:
  ```json
  {
    "email": "user@example.com",
    "full_name": "User Name",
    "password": "SecurePass123",
    "role": "student" or "admin"
  }
  ```
- **Response**: User object with id, email, full_name, role
- **Status**: 201 Created
- **Errors**: 400 (duplicate email, invalid email, weak password)

#### POST /auth/login
- **Description**: Get JWT token for authentication
- **Auth**: None
- **Body**:
  ```json
  {
    "email": "user@example.com",
    "password": "SecurePass123"
  }
  ```
- **Response**: 
  ```json
  {
    "access_token": "eyJ...",
    "token_type": "bearer"
  }
  ```
- **Status**: 200 OK
- **Errors**: 401 (invalid credentials)

---

### Chat

#### POST /chat/ask
- **Description**: Ask AI a question (answer sourced from uploaded knowledge)
- **Auth**: Required (Student or Admin)
- **Rate Limit**: 30 per minute
- **Body**:
  ```json
  {
    "question": "Your question here"
  }
  ```
- **Response**:
  ```json
  {
    "answer": "Answer from knowledge base",
    "confidence": 0.85,
    "source": "document_name.txt",
    "unresolved": false
  }
  ```
- **Status**: 200 OK
- **Errors**: 401 (no auth), 400 (question too short/long)

#### GET /chat/history
- **Description**: Get conversation history for current user
- **Auth**: Required (Student or Admin)
- **Query Parameters**:
  - `page` (int, default: 1, min: 1)
  - `size` (int, default: 20, min: 1, max: 100)
- **Response**: Array of ChatHistoryItem objects
  ```json
  [
    {
      "id": 1,
      "question": "...",
      "answer": "...",
      "confidence": 0.85,
      "source": "...",
      "created_at": "2024-05-12T10:30:00"
    }
  ]
  ```
- **Status**: 200 OK
- **Errors**: 401 (no auth)

---

### Documents (Admin Only)

#### POST /documents/upload
- **Description**: Upload a knowledge document (PDF, DOCX, or TXT)
- **Auth**: Required (Admin only)
- **Content-Type**: multipart/form-data
- **Parameters**: `file` (binary file, max 10MB)
- **Supported Types**: .pdf, .docx, .txt
- **Response**:
  ```json
  {
    "id": 1,
    "filename": "document.txt",
    "file_type": "txt",
    "source_type": "upload",
    "created_at": "2024-05-12T10:30:00"
  }
  ```
- **Status**: 200 OK
- **Errors**: 400 (bad file type, too large), 403 (not admin)

#### GET /documents
- **Description**: List all uploaded documents
- **Auth**: Required (Admin only)
- **Query Parameters**:
  - `page` (int, default: 1)
  - `size` (int, default: 20, max: 100)
- **Response**: Array of Document objects
- **Status**: 200 OK
- **Errors**: 403 (not admin)

#### DELETE /documents/{id}
- **Description**: Delete a document and remove from vector DB
- **Auth**: Required (Admin only)
- **Path Parameters**: `id` (document ID)
- **Response**:
  ```json
  {
    "message": "Document deleted"
  }
  ```
- **Status**: 200 OK
- **Errors**: 404 (document not found), 403 (not admin)

---

### Website Sources (Admin Only)

#### POST /sources/website
- **Description**: Add a website as knowledge source (automatically scraped)
- **Auth**: Required (Admin only)
- **Body**:
  ```json
  {
    "url": "https://example.edu/faq"
  }
  ```
- **Response**:
  ```json
  {
    "id": 1,
    "url": "https://example.edu/faq",
    "status": "indexed",
    "created_at": "2024-05-12T10:30:00"
  }
  ```
- **Status**: 200 OK
- **Errors**: 400 (bad URL, unreachable URL, duplicate), 403 (not admin)

#### GET /sources/website
- **Description**: List all website sources
- **Auth**: Required (Admin only)
- **Response**: Array of WebsiteSource objects
- **Status**: 200 OK
- **Errors**: 403 (not admin)

---

### Admin Operations

#### GET /admin/unresolved
- **Description**: Get all unanswered questions waiting for admin response
- **Auth**: Required (Admin only)
- **Response**: Array of AdminUnresolvedItem objects
  ```json
  [
    {
      "id": 1,
      "user_id": 2,
      "question": "User's question",
      "status": "pending",
      "admin_response": null,
      "created_at": "2024-05-12T10:30:00"
    }
  ]
  ```
- **Status**: 200 OK
- **Errors**: 403 (not admin)

#### POST /admin/respond
- **Description**: Answer an unresolved question (adds to FAQ memory)
- **Auth**: Required (Admin only)
- **Body**:
  ```json
  {
    "unresolved_id": 1,
    "response": "Admin's answer to the question"
  }
  ```
- **Response**:
  ```json
  {
    "message": "Response saved and indexed"
  }
  ```
- **Status**: 200 OK
- **Errors**: 404 (question not found), 403 (not admin), 400 (invalid response)

#### GET /admin/analytics
- **Description**: Get system analytics
- **Auth**: Required (Admin only)
- **Response**:
  ```json
  {
    "total_users": 10,
    "total_documents": 5,
    "total_questions": 42,
    "unresolved_questions": 2
  }
  ```
- **Status**: 200 OK
- **Errors**: 403 (not admin)

---

## ❌ Error Codes & Handling

| Code | Meaning | Solution |
|------|---------|----------|
| **200** | OK | Success! |
| **201** | Created | Resource created successfully |
| **400** | Bad Request | Check your request format/values |
| **401** | Unauthorized | Missing/invalid JWT token - click Authorize |
| **403** | Forbidden | Not admin on admin endpoint |
| **404** | Not Found | Resource doesn't exist |
| **422** | Validation Error | Invalid input format |
| **429** | Rate Limited | Too many requests - wait and retry |
| **500** | Server Error | Unexpected error - check logs |

### Common Error Messages & Fixes

```
"Could not validate credentials"
→ Token is invalid or expired
→ Re-login and paste new token

"Admin access required"
→ Using student token on admin endpoint
→ Click Authorize and switch to admin token

"Email already registered"
→ Email is already in use
→ Register with different email

"File exceeds max size"
→ File is > 10MB
→ Use smaller file

"Unable to fetch website content"
→ Website is not accessible
→ Use different URL

"Rate limit exceeded"
→ Called endpoint too many times too fast
→ Wait 1 minute and retry
```

---

## 🧪 Testing Examples

### Example 1: Complete Student Flow

**Scenario**: Student asks two questions, second is duplicate

```
1. Register student
2. Register admin
3. Admin login → get admin token
4. Admin authorize in Swagger
5. Admin uploads FAQ file
6. Student login → get student token
7. Student authorize in Swagger
8. Student asks: "What is tuition?"
   → Response: {"answer": "...", "confidence": 0.92, ...}
9. Student asks: "What is tuition?" (again)
   → Response: SAME as before (detected duplicate)
10. Student gets history
    → Returns both questions
```

### Example 2: Unresolved Question Flow

**Scenario**: Question not in knowledge base

```
1. Student asks: "What is the dormitory policy?"
2. AI searches knowledge base → no match
3. Response: {"answer": "...", "unresolved": true, ...}
4. Admin checks unresolved: GET /admin/unresolved
   → Returns the question
5. Admin responds: POST /admin/respond
   → Response is added to FAQ memory
6. Student asks same question again
   → Now AI finds the admin response!
```

### Example 3: Multiple Sources

**Scenario**: Admin adds both document and website

```
1. Admin uploads: "syllabus.txt"
2. Admin uploads: "policies.docx"
3. Admin adds: "https://university.edu/faqs"
4. Student asks question
5. AI searches all three sources
6. Returns answer with source name: "syllabus.txt, policies.docx"
```

---

## 🔐 Authorization Usage

Every protected request needs this header:
```
Authorization: Bearer YOUR_TOKEN_HERE
```

In Swagger UI:
1. Click **Authorize** button (green, top right)
2. Copy your JWT from login response
3. Paste in format: `Bearer YOUR_TOKEN`
4. Click **Authorize**
5. All requests now include the token!

---

## 📊 Rate Limits

- **Register**: 10 per minute
- **Login**: 20 per minute
- **Ask Question**: 30 per minute
- **Other endpoints**: 60 per minute (default)

If you hit limit:
```json
{
  "detail": "Rate limit exceeded"
}
```
Status: **429** - Wait 1 minute and retry

---

## ✅ Testing Checklist

Before going to production:

- [ ] GET /health returns 200
- [ ] POST /auth/register works
- [ ] POST /auth/login returns token
- [ ] Authorization in Swagger works
- [ ] Document upload works
- [ ] Chat ask works with knowledge
- [ ] Chat history shows questions
- [ ] Admin can see unresolved
- [ ] Admin can respond and it's indexed
- [ ] Duplicate detection works
- [ ] Confidence scores make sense
- [ ] Error codes are correct
- [ ] Rate limiting works
- [ ] Analytics endpoint works

---

## 🚀 Next Steps

1. ✅ Backend is running
2. ✅ Open http://localhost:8000/docs
3. ✅ Follow the testing flow above
4. ✅ Verify all endpoints work as documented
5. ✅ Check responses match expected outputs
6. ✅ Test error cases (401, 403, 400, etc.)
7. ✅ Deploy when satisfied!

---

**Documentation Complete!** All 13 endpoints are implemented, secured, and ready for testing. 🎉

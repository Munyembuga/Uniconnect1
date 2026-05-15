# Swagger UI Testing Guide - Complete Walkthrough

This guide shows you exactly how to test the UniConnectAI API using Swagger UI interactively.

---

## Prerequisites

1. Backend running at `http://localhost:8000`
2. Open browser: `http://localhost:8000/docs`

---

## Part 1: Understanding Swagger UI Interface

When you open Swagger UI, you'll see:
- **Left sidebar**: List of all endpoints grouped by tags (Auth, Chat, Documents, etc.)
- **Main panel**: Details for each endpoint
- **Try It Out button**: Click to test an endpoint
- **Execute button**: Sends the request
- **Response section**: Shows the server response

---

## Part 2: Testing Flow (Step by Step)

### STEP 1: Check API Health

**Endpoint**: `GET /health`

1. Scroll to the bottom of the endpoint list
2. Find **"GET /health"** (usually last)
3. Click on it to expand
4. Click **"Try it out"** button
5. Click **"Execute"**

**Expected Response**:
```json
{
  "status": "ok"
}
```
Status code: **200**

---

### STEP 2: Register Users

#### Create Admin User

**Endpoint**: `POST /auth/register`

1. In left sidebar, find **Authentication** section
2. Expand **POST /auth/register**
3. Click **"Try it out"**
4. The request body will appear as a text box
5. Replace the example with:

```json
{
  "email": "admin@uni.com",
  "full_name": "Admin User",
  "password": "StrongPass123",
  "role": "admin"
}
```

6. Click **"Execute"**

**Expected Response**:
```json
{
  "id": 1,
  "email": "admin@uni.com",
  "full_name": "Admin User",
  "role": "admin"
}
```
Status code: **201**

---

#### Create Student User

1. Go back to **POST /auth/register**
2. Click **"Try it out"** again
3. Enter:

```json
{
  "email": "student@uni.com",
  "full_name": "Student User",
  "password": "StrongPass123",
  "role": "student"
}
```

4. Click **"Execute"**

**Expected Response**:
```json
{
  "id": 2,
  "email": "student@uni.com",
  "full_name": "Student User",
  "role": "student"
}
```
Status code: **201**

---

### STEP 3: Login to Get JWT Tokens

#### Admin Login

**Endpoint**: `POST /auth/login`

1. Expand **POST /auth/login**
2. Click **"Try it out"**
3. Enter:

```json
{
  "email": "admin@uni.com",
  "password": "StrongPass123"
}
```

4. Click **"Execute"**

**Expected Response**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**IMPORTANT**: Copy the entire `access_token` value. You'll need it for next steps.
Status code: **200**

---

#### Student Login

1. Expand **POST /auth/login**
2. Click **"Try it out"**
3. Enter:

```json
{
  "email": "student@uni.com",
  "password": "StrongPass123"
}
```

4. Click **"Execute"**
5. Copy the `access_token` for later use.

---

### STEP 4: Authorize Swagger to Use Your Token

**This is CRITICAL for testing protected endpoints!**

1. Look for the green **"Authorize"** button at the top of Swagger UI
2. Click it
3. A modal will pop up with a text field
4. Paste your ADMIN token in this format:

```
Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

(Include "Bearer " followed by your token)

5. Click **"Authorize"** button in the modal
6. Click **"Close"**

Now Swagger will automatically include this token in all requests!

---

### STEP 5: Admin Uploads Knowledge

#### Upload a Document

**Endpoint**: `POST /documents/upload`

1. In **Documents** section, find **POST /documents/upload**
2. Click to expand
3. Click **"Try it out"**
4. You'll see a file upload field
5. Either:
   - Drag and drop a PDF/DOCX/TXT file, OR
   - Click "Choose File" button

**Test with a sample file**:
Create a file named `sample_faq.txt` with content like:
```
Q: What is the admission deadline?
A: The admission deadline is August 31st.

Q: What is the semester fee?
A: The semester fee is $5000.
```

6. Select this file
7. Click **"Execute"**

**Expected Response**:
```json
{
  "id": 1,
  "filename": "sample_faq.txt",
  "file_type": "txt",
  "source_type": "upload",
  "created_at": "2024-05-12T10:30:00"
}
```
Status code: **200**

---

#### List Uploaded Documents

**Endpoint**: `GET /documents`

1. Find **GET /documents**
2. Click to expand
3. Click **"Try it out"**
4. Leave query parameters as default (page=1, size=20)
5. Click **"Execute"**

**Expected Response**:
```json
[
  {
    "id": 1,
    "filename": "sample_faq.txt",
    "file_type": "txt",
    "source_type": "upload",
    "created_at": "2024-05-12T10:30:00"
  }
]
```
Status code: **200**

---

#### Add Website Source

**Endpoint**: `POST /sources/website`

1. In **Website Sources** section, find **POST /sources/website**
2. Click to expand
3. Click **"Try it out"**
4. Enter:

```json
{
  "url": "https://example.edu/faq"
}
```

5. Click **"Execute"**

**Expected Response**:
```json
{
  "id": 1,
  "url": "https://example.edu/faq",
  "status": "indexed",
  "created_at": "2024-05-12T10:35:00"
}
```
Status code: **200**

**Note**: Website must be real and accessible!

---

#### List Website Sources

**Endpoint**: `GET /sources/website`

1. Find **GET /sources/website**
2. Click to expand
3. Click **"Try it out"**
4. Click **"Execute"**

**Expected Response**:
```json
[
  {
    "id": 1,
    "url": "https://example.edu/faq",
    "status": "indexed",
    "created_at": "2024-05-12T10:35:00"
  }
]
```
Status code: **200**

---

### STEP 6: Switch to Student Token and Ask Questions

**Re-authorize with STUDENT token**:

1. Click the green **"Authorize"** button again
2. Clear the current token
3. Paste your STUDENT token in format:

```
Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

4. Click **"Authorize"** → **"Close"**

---

#### Ask a Question

**Endpoint**: `POST /chat/ask`

1. In **Chat** section, find **POST /chat/ask**
2. Click to expand
3. Click **"Try it out"**
4. Enter:

```json
{
  "question": "What is the admission deadline?"
}
```

5. Click **"Execute"**

**Possible Response A** (if knowledge found):
```json
{
  "answer": "The admission deadline is August 31st.",
  "confidence": 0.87,
  "source": "sample_faq.txt",
  "unresolved": false
}
```

**Possible Response B** (if not found):
```json
{
  "answer": "I couldn't find this information. Admin will review your question.",
  "confidence": 0.0,
  "source": null,
  "unresolved": true
}
```

Status code: **200**

---

#### Get Chat History

**Endpoint**: `GET /chat/history`

1. Find **GET /chat/history**
2. Click to expand
3. Click **"Try it out"**
4. Parameters are pre-filled (page=1, size=20)
5. Click **"Execute"**

**Expected Response**:
```json
[
  {
    "id": 1,
    "question": "What is the admission deadline?",
    "answer": "The admission deadline is August 31st.",
    "confidence": 0.87,
    "source": "sample_faq.txt",
    "created_at": "2024-05-12T10:40:00"
  }
]
```
Status code: **200**

---

### STEP 7: Switch Back to Admin and Handle Unresolved Questions

**Re-authorize with ADMIN token**:

1. Click **"Authorize"**
2. Clear and paste your ADMIN token
3. Click **"Authorize"** → **"Close"**

---

#### List Unresolved Questions

**Endpoint**: `GET /admin/unresolved`

1. In **Admin** section, find **GET /admin/unresolved**
2. Click to expand
3. Click **"Try it out"**
4. Click **"Execute"**

**Expected Response** (if student asked unresolved question):
```json
[
  {
    "id": 1,
    "user_id": 2,
    "question": "What is the parking fee?",
    "status": "pending",
    "admin_response": null,
    "created_at": "2024-05-12T10:45:00"
  }
]
```

Status code: **200**

---

#### Respond to Unresolved Question

**Endpoint**: `POST /admin/respond`

1. Find **POST /admin/respond**
2. Click to expand
3. Click **"Try it out"**
4. Enter (use the `unresolved_id` from previous response):

```json
{
  "unresolved_id": 1,
  "response": "The parking fee is $200 per semester for students."
}
```

5. Click **"Execute"**

**Expected Response**:
```json
{
  "message": "Response saved and indexed"
}
```

Status code: **200**

**What just happened**: 
- The response was saved in database
- It was automatically added to FAQ memory
- It's now indexed in ChromaDB for future searches

---

#### Get Analytics

**Endpoint**: `GET /admin/analytics`

1. Find **GET /admin/analytics**
2. Click to expand
3. Click **"Try it out"**
4. Click **"Execute"**

**Expected Response**:
```json
{
  "total_users": 2,
  "total_documents": 1,
  "total_questions": 2,
  "unresolved_questions": 0
}
```

Status code: **200**

---

## Part 3: Testing Error Cases

### Test 403 Forbidden (Student accessing Admin endpoint)

1. Keep STUDENT token authorized
2. Try to call **GET /admin/unresolved**
3. Click **"Try it out"** → **"Execute"**

**Expected Response**:
```json
{
  "detail": "Admin access required"
}
```
Status code: **403**

---

### Test 401 Unauthorized (No token)

1. Click **"Authorize"** button
2. Click **"Logout"** button (clears token)
3. Try to call **GET /chat/history**
4. Click **"Try it out"** → **"Execute"**

**Expected Response**:
```json
{
  "detail": "Not authenticated"
}
```
Status code: **401**

---

### Test 400 Bad Request (Invalid email on register)

1. Find **POST /auth/register**
2. Click **"Try it out"**
3. Enter:

```json
{
  "email": "not-an-email",
  "full_name": "User",
  "password": "Pass123",
  "role": "student"
}
```

4. Click **"Execute"**

**Expected Response**:
```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": ["body", "email"],
      "msg": "value is not a valid email address"
    }
  ]
}
```
Status code: **422**

---

### Test 429 Rate Limit

1. Authorize with any token
2. Call **POST /auth/login** repeatedly very quickly (>20 times in 1 minute)

**Expected Response** (after limit):
```json
{
  "detail": "Rate limit exceeded"
}
```
Status code: **429**

---

## Part 4: Complete Test Scenario

### Full Happy Path Test

Follow this exact sequence to test the complete workflow:

1. ✅ GET /health → Check API is running
2. ✅ POST /auth/register (admin) → Create admin user
3. ✅ POST /auth/register (student) → Create student user
4. ✅ POST /auth/login (admin) → Get admin token
5. ✅ POST /auth/login (student) → Get student token
6. ✅ Switch to ADMIN token
7. ✅ POST /documents/upload → Upload knowledge file
8. ✅ GET /documents → List documents
9. ✅ POST /sources/website → Add website source
10. ✅ GET /sources/website → List sources
11. ✅ Switch to STUDENT token
12. ✅ POST /chat/ask → Ask a question
13. ✅ GET /chat/history → Get chat history
14. ✅ Switch to ADMIN token
15. ✅ GET /admin/unresolved → Check unresolved queue
16. ✅ POST /admin/respond → Respond to unresolved
17. ✅ GET /admin/analytics → View analytics

---

## Part 5: Common Issues & Solutions

### Issue: "Could not validate credentials"

**Cause**: Token is invalid or expired
**Solution**: 
- Re-login and get a new token
- Click Authorize again with new token

---

### Issue: "Admin access required"

**Cause**: Using a student token on admin endpoints
**Solution**:
- Switch to admin token using Authorize button

---

### Issue: "Email already registered"

**Cause**: You registered the same email twice
**Solution**:
- Use a different email address

---

### Issue: File upload fails with 400

**Cause**: File type not supported or file too large
**Solution**:
- Use only .pdf, .docx, or .txt files
- File must be < 10MB
- Verify database connection

---

### Issue: Website source returns 400 "Unable to fetch website content"

**Cause**: Website is unreachable or private
**Solution**:
- Use a public, accessible URL
- Try: https://docs.python.org/

---

## Summary Table

| Endpoint | Method | Auth Required | Role Required | Purpose |
|----------|--------|---------------|---------------|---------|
| /health | GET | No | - | Check if API is running |
| /auth/register | POST | No | - | Create new user |
| /auth/login | POST | No | - | Get JWT token |
| /chat/ask | POST | Yes | student | Ask a question |
| /chat/history | GET | Yes | student | Get conversation history |
| /documents/upload | POST | Yes | admin | Upload knowledge document |
| /documents | GET | Yes | admin | List documents |
| /documents/{id} | DELETE | Yes | admin | Delete document |
| /sources/website | POST | Yes | admin | Add website source |
| /sources/website | GET | Yes | admin | List website sources |
| /admin/unresolved | GET | Yes | admin | View unresolved questions |
| /admin/respond | POST | Yes | admin | Respond to unresolved question |
| /admin/analytics | GET | Yes | admin | Get system analytics |

---

## Tips for Efficient Testing

1. **Keep browser developer tools open** (F12) to see actual HTTP requests
2. **Copy responses** into a text editor for reference
3. **Use Postman** after Swagger for more complex scenarios
4. **Check database** to verify data was actually saved
5. **Test error cases** to understand error messages

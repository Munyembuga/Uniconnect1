# RAG Testing Guide - Verify Document Indexing & Question Answering

This guide will walk you through testing the complete RAG pipeline to ensure documents are properly indexed and can answer questions.

---

## Prerequisites

1. Backend running at `http://localhost:8000`
2. Open Swagger UI: `http://localhost:8000/docs`
3. Admin and Student users created (see SWAGGER_TESTING_GUIDE.md)

---

## Step-by-Step Testing

### STEP 1: Create Test Document

Create a file named `test_faq.txt` with clear content:

```
FREQUENTLY ASKED QUESTIONS

Q: What is the admission deadline?
A: The admission deadline for Fall 2024 is August 31st, 2024. All applications must be submitted before midnight PST.

Q: What are the semester fees?
A: The semester fees are as follows:
- Full-time students (12+ credit hours): $5,000
- Part-time students (less than 12 credit hours): $400 per credit hour
- Online courses: $350 per credit hour

Q: How do I apply for financial aid?
A: To apply for financial aid, visit the Financial Aid office on the third floor of the Student Center. You will need:
1. Proof of enrollment or letter of acceptance
2. Valid government ID
3. Most recent tax documents
4. Completed FAFSA form (available at fafsa.ed.gov)

Q: When are courses available?
A: Courses are offered in three formats:
- Fall Semester: August 25 - December 15
- Spring Semester: January 10 - May 10
- Summer Session: June 1 - July 31

Q: What is the campus location?
A: Our main campus is located at 123 University Avenue, Springfield, IL 62701. We also have satellite campuses in Chicago and Carbondale.
```

Save this file somewhere accessible.

---

### STEP 2: Login & Get Tokens

#### Step 2a: Register Admin User
1. Go to Swagger UI: `http://localhost:8000/docs`
2. Find `POST /auth/register`
3. Click "Try it out"
4. Enter:
```json
{
  "email": "admin@university.edu",
  "full_name": "Admin User",
  "password": "AdminPass123!",
  "role": "admin"
}
```
5. Click "Execute"
6. Expected: Status 201, user created

#### Step 2b: Register Student User
1. Find `POST /auth/register` again
2. Click "Try it out"
3. Enter:
```json
{
  "email": "student@university.edu",
  "full_name": "Student User",
  "password": "StudentPass123!",
  "role": "student"
}
```
4. Click "Execute"
5. Expected: Status 201

#### Step 2c: Login Admin
1. Find `POST /auth/login`
2. Click "Try it out"
3. Enter:
```json
{
  "email": "admin@university.edu",
  "password": "AdminPass123!"
}
```
4. Click "Execute"
5. **COPY the `access_token` value (entire token string)**
6. Expected: Status 200 with JWT token

#### Step 2d: Login Student
1. Find `POST /auth/login`
2. Click "Try it out"
3. Enter:
```json
{
  "email": "student@university.edu",
  "password": "StudentPass123!"
}
```
4. Click "Execute"
5. **COPY the `access_token` value**
6. Expected: Status 200

---

### STEP 3: Authorize Swagger with Admin Token

1. Click the green **"Authorize"** button at top of Swagger
2. In the modal that appears, paste:
```
Bearer <PASTE_ADMIN_TOKEN_HERE>
```
(Include "Bearer " prefix)
3. Click "Authorize" button
4. Click "Close"

Now all requests will use your admin token.

---

### STEP 4: Upload Document and Check Status

This is the KEY TEST to verify synchronous processing.

1. Find `POST /documents/upload`
2. Click to expand
3. Click "Try it out"
4. Click "Choose Files" and select your `test_faq.txt`
5. Click "Execute"

**WATCH THE RESPONSE CAREFULLY:**

Expected Response (Status 200):
```json
{
  "id": 1,
  "filename": "test_faq.txt",
  "file_type": "txt",
  "source_type": "upload",
  "status": "completed",     ← THIS SHOULD BE "completed" NOT "processing"!
  "created_at": "2024-05-13T10:30:00"
}
```

**CRITICAL**: If status shows `"processing"`, the fix didn't work. Contact for debugging.

---

### STEP 5: List Documents & Verify Status

1. Find `GET /documents`
2. Click to expand
3. Click "Try it out"
4. Leave parameters as default
5. Click "Execute"

Expected Response (Status 200):
```json
[
  {
    "id": 1,
    "filename": "test_faq.txt",
    "file_type": "txt",
    "source_type": "upload",
    "status": "completed",   ← Should show "completed"
    "created_at": "2024-05-13T10:30:00"
  }
]
```

✅ **If status is "completed", document is ready to search!**

---

### STEP 6: Switch to Student Token

1. Click **"Authorize"** button again
2. Clear the current token
3. Paste:
```
Bearer <PASTE_STUDENT_TOKEN_HERE>
```
4. Click "Authorize"
5. Click "Close"

Now all requests use the student token.

---

### STEP 7: Ask Questions About the Document

#### Question 1: Simple Answer from FAQ
1. Find `POST /chat/ask`
2. Click to expand
3. Click "Try it out"
4. Enter:
```json
{
  "question": "What is the admission deadline?"
}
```
5. Click "Execute"

**Expected Response (Status 200):**
```json
{
  "answer": "The admission deadline for Fall 2024 is August 31st, 2024.",
  "confidence": 0.85,
  "source": "test_faq.txt",
  "unresolved": false
}
```

✅ **SUCCESS**: If you get this, the RAG pipeline works!

If you get `unresolved: true` with fallback message, see **Troubleshooting** section below.

#### Question 2: Multi-Part Answer
1. Find `POST /chat/ask`
2. Click "Try it out"
3. Enter:
```json
{
  "question": "How much do semester fees cost?"
}
```
4. Click "Execute"

Expected: Should answer with the fee structure from the document.

#### Question 3: Question Not in Document
1. Find `POST /chat/ask`
2. Click "Try it out"
3. Enter:
```json
{
  "question": "What is the mascot of the university?"
}
```
4. Click "Execute"

Expected: Should mark as unresolved (not in document) ✓

---

### STEP 8: View Chat History

1. Find `GET /chat/history`
2. Click to expand
3. Click "Try it out"
4. Click "Execute"

Expected Response (Status 200):
```json
[
  {
    "id": 1,
    "question": "What is the admission deadline?",
    "answer": "The admission deadline for Fall 2024 is August 31st, 2024.",
    "confidence": 0.85,
    "source": "test_faq.txt",
    "created_at": "2024-05-13T10:35:00"
  },
  {
    "id": 2,
    "question": "How much do semester fees cost?",
    "answer": "...",
    "confidence": 0.82,
    "source": "test_faq.txt",
    "created_at": "2024-05-13T10:36:00"
  },
  {
    "id": 3,
    "question": "What is the mascot of the university?",
    "answer": "I couldn't find this information. Admin will review your question.",
    "confidence": 0.0,
    "source": null,
    "created_at": "2024-05-13T10:37:00"
  }
]
```

✅ **SUCCESS**: Chat history shows all your questions and answers!

---

### STEP 9: Switch Back to Admin & Check Unresolved

1. Click **"Authorize"** button
2. Paste admin token in format:
```
Bearer <ADMIN_TOKEN>
```
3. Click "Authorize" → "Close"

#### View Unresolved Questions
1. Find `GET /admin/unresolved`
2. Click to expand
3. Click "Try it out"
4. Click "Execute"

Expected Response:
```json
[
  {
    "id": 1,
    "user_id": 2,
    "question": "What is the mascot of the university?",
    "status": "pending",
    "admin_response": null,
    "created_at": "2024-05-13T10:37:00"
  }
]
```

✅ **SUCCESS**: Admin can see questions that couldn't be answered!

---

### STEP 10: Admin Responds to Unresolved Question

1. Find `POST /admin/respond`
2. Click to expand
3. Click "Try it out"
4. Enter:
```json
{
  "unresolved_id": 1,
  "response": "Our university mascot is the Thunderbird. It represents strength and vision!"
}
```
5. Click "Execute"

Expected Response (Status 200):
```json
{
  "message": "Response saved and indexed"
}
```

---

### STEP 11: Student Asks Same Question Again

1. Click "Authorize" and switch to **student token**
2. Find `POST /chat/ask`
3. Click "Try it out"
4. Enter:
```json
{
  "question": "What is the mascot of the university?"
}
```
5. Click "Execute"

Expected Response:
```json
{
  "answer": "Our university mascot is the Thunderbird. It represents strength and vision!",
  "confidence": 0.88,
  "source": "faq_memory",
  "unresolved": false
}
```

✅ **SUCCESS**: Admin's response is now available to all students!

---

### STEP 12: Check Analytics

1. Switch to **admin token**
2. Find `GET /admin/analytics`
3. Click to expand
4. Click "Try it out"
5. Click "Execute"

Expected Response:
```json
{
  "total_users": 2,
  "total_documents": 1,
  "total_questions": 4,
  "unresolved_questions": 0
}
```

---

## Troubleshooting Guide

### Problem 1: Document Status Shows "processing" Not "completed"

**Indicates**: Synchronous embedding failed
**Fixes**:
1. Check backend console for error messages
2. Ensure the text file is not empty
3. Try with a simpler test file
4. Check disk space in `backend/uploads/` directory
5. Verify Python can write to the uploads directory

### Problem 2: Upload Returns Status 400 - "Unsupported file type"

**Causes**: File extension not .pdf, .docx, or .txt
**Fix**: Use one of the supported formats

### Problem 3: Upload Returns Status 500

**Indicates**: Error during embedding generation
**Check**:
1. Backend console logs
2. File size (must be < 10MB)
3. File integrity (try opening file locally)
4. Try with plain text file first

### Problem 4: Question Returns "unresolved" Even Though Document Contains Answer

**Possible Causes**:

#### Cause A: Database wasn't reset after code changes
```bash
# Reset database (will lose all data)
rm backend/app.db
# Restart backend - it will recreate the database
```

#### Cause B: Confidence threshold too high
1. Check confidence value in response (e.g., 0.65)
2. If confidence < 0.3 (default threshold), it's marked unresolved
3. To test with lower threshold, edit `app/core/config.py`:
```python
confidence_threshold: float = Field(default=0.1, ...)  # Lower for testing
```

#### Cause C: Wrong semantic matching
- Try uploading a document with very clear Q&A format
- Embed questions should match embedded document chunks
- The mock embedding service should work, but real embeddings would be better

#### Cause D: Vector store not loaded properly
1. Restart backend
2. Backend will auto-load all chunks from DB on startup
3. Check backend console logs for "Loaded X chunks"

### Problem 5: Same Question Asked Twice Returns Different Answers

**Root Cause**: This shouldn't happen. Questions are cached.
**Check**: 
1. Are you asking the exact same question?
2. Slight variations will trigger new searches
3. Answers might vary based on LLM temperature (randomness)

### Problem 6: LLM Returns "I couldn't find this information" for Valid Questions

**Causes**:
1. **No API key configured**
   - Check: Do you have `OPENAI_API_KEY` or `GEMINI_API_KEY` in `.env`?
   - If not, LLM falls back to generic response
   - Get key: https://platform.openai.com/api-keys

2. **Wrong API provider selected**
   - Check: `.env` has `AI_PROVIDER=openai` or `AI_PROVIDER=gemini`
   - And the corresponding API key is set

3. **Low confidence score**
   - Document chunks don't match the question semantically
   - Try clearer, more specific questions
   - Try uploading document with clear Q&A format

### Problem 7: Backend Crash on Document Upload

**Check**:
1. Python version (should be 3.13, not 3.14 per notes)
2. Required packages installed: `pip install -r requirements.txt`
3. PyPDF2 or python-docx installed properly
4. Check console for specific error

---

## Performance Checklist

After fixes, you should see:

- ✅ Document upload completes in 2-5 seconds (not queued)
- ✅ Status shows "completed" immediately (not "processing")
- ✅ Questions answer in 2-10 seconds (depending on LLM)
- ✅ Same question asked twice returns cached answer (<100ms)
- ✅ Confidence scores 0.3-1.0 for real matches
- ✅ Unresolved questions marked correctly

---

## Summary

Your RAG system is working correctly if:

1. ✅ Document uploads with status="completed"
2. ✅ Questions about document content are answered immediately
3. ✅ Confidence scores are high (>0.7) for good matches
4. ✅ Unresolved questions are marked and admin can respond
5. ✅ Chat history shows all conversations
6. ✅ Admin responses are indexed and available to students

If any step fails, see Troubleshooting section above.

**Next**: You can now use this to test with different document types (PDF, DOCX) and content lengths!

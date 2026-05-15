# API Documentation Index

**All UniConnectAI APIs are fully implemented and ready to test!** ✅

---

## 📚 Documentation Files (Read in This Order)

### 1. **QUICK_START.md** ← Start here!
   - Installation checklist
   - Quick reference for testing
   - Expected results table
   - Troubleshooting tips

### 2. **SWAGGER_TESTING_GUIDE.md** ← Main testing guide
   - Step-by-step Swagger UI walkthrough
   - Every endpoint tested with examples
   - Error cases and solutions
   - Complete testing scenario

### 3. **API_DOCUMENTATION.md** ← Full reference
   - All 13 endpoints detailed
   - Request/response formats
   - Rate limits and authorization
   - Testing examples

### 4. **API_TESTING_GUIDE.md** ← Curl examples
   - Command-line testing with curl
   - Postman collection structure
   - Authorization rules
   - Error codes table

### 5. **README.md** ← Project overview
   - Architecture and setup
   - Deployment instructions
   - Database schema
   - Security checklist

---

## 🚀 Quick Navigation

### "I want to test now"
→ Read [SWAGGER_TESTING_GUIDE.md](SWAGGER_TESTING_GUIDE.md)

### "I want the reference"
→ Read [API_DOCUMENTATION.md](API_DOCUMENTATION.md)

### "I want curl examples"
→ Read [API_TESTING_GUIDE.md](API_TESTING_GUIDE.md)

### "I want to deploy"
→ Read [README.md](README.md)

### "I'm stuck"
→ Read [QUICK_START.md](QUICK_START.md) troubleshooting section

---

## 📋 API Endpoints Summary

| # | Method | Endpoint | Auth | Role | Purpose |
|----|--------|----------|------|------|---------|
| 1 | GET | /health | ❌ | - | Check API status |
| 2 | POST | /auth/register | ❌ | - | Create user |
| 3 | POST | /auth/login | ❌ | - | Get JWT token |
| 4 | POST | /chat/ask | ✅ | 👤/👨‍💼 | Ask question |
| 5 | GET | /chat/history | ✅ | 👤/👨‍💼 | Get conversations |
| 6 | POST | /documents/upload | ✅ | 👨‍💼 | Upload document |
| 7 | GET | /documents | ✅ | 👨‍💼 | List documents |
| 8 | DELETE | /documents/{id} | ✅ | 👨‍💼 | Delete document |
| 9 | POST | /sources/website | ✅ | 👨‍💼 | Add website |
| 10 | GET | /sources/website | ✅ | 👨‍💼 | List websites |
| 11 | GET | /admin/unresolved | ✅ | 👨‍💼 | View unresolved |
| 12 | POST | /admin/respond | ✅ | 👨‍💼 | Respond to question |
| 13 | GET | /admin/analytics | ✅ | 👨‍💼 | Get analytics |

Legend: ❌ = No auth | ✅ = Auth required | 👤 = Student | 👨‍💼 = Admin

---

## 🧪 Testing Checklist

After backend starts, do this:

- [ ] Open http://localhost:8000/health → See `{"status":"ok"}`
- [ ] Open http://localhost:8000/docs → See Swagger UI
- [ ] Register admin and student users
- [ ] Login and copy JWT tokens
- [ ] Click Authorize in Swagger, paste admin token
- [ ] Upload a text file with Q&A
- [ ] Switch to student token
- [ ] Ask a question and see AI answer
- [ ] Check chat history
- [ ] Switch back to admin
- [ ] Check unresolved questions
- [ ] Respond to one
- [ ] Check analytics

✅ If all above work, all APIs are functional!

---

## 📖 What Each API Does

### Authentication APIs
- **Register**: Create admin or student account
- **Login**: Get JWT for authenticated requests

### Chat APIs
- **Ask**: Submit question, get AI answer from knowledge base
- **History**: See all your past conversations

### Document APIs
- **Upload**: Add PDF, DOCX, or TXT as knowledge source
- **List**: See all uploaded documents
- **Delete**: Remove a document

### Website APIs
- **Add**: Provide website URL, auto-scrape content
- **List**: See all website sources

### Admin APIs
- **Unresolved**: See questions AI couldn't answer
- **Respond**: Answer a question, it's added to FAQ memory
- **Analytics**: System statistics

---

## 🔄 Data Flow Example

```
1. Admin uploads FAQ.txt
   ↓
2. AI extracts text and chunks it
   ↓
3. Embeddings generated (sentence-transformers)
   ↓
4. Stored in ChromaDB vector database
   ↓
5. Student asks: "What is tuition?"
   ↓
6. Question embedded and searched in ChromaDB
   ↓
7. Top 5 matching chunks retrieved
   ↓
8. Sent to OpenAI with strict RAG prompt
   ↓
9. AI generates answer based ONLY on context
   ↓
10. If confidence too low:
    ├─ Save as unresolved question
    └─ Return fallback response
    
11. Admin reviews unresolved and responds
    ↓
12. Response added to FAQ memory
    ↓
13. Next similar question finds this response!
```

---

## 🔐 Security Features

- ✅ JWT Bearer token authentication
- ✅ Role-based access control (admin/student)
- ✅ Password hashing (bcrypt)
- ✅ Rate limiting per endpoint
- ✅ Input validation and sanitization
- ✅ CORS configuration
- ✅ SQLAlchemy ORM protection
- ✅ Async database operations

---

## 🎯 Testing Path (For First-Time User)

### Path 1: Swagger UI (Recommended - Visual & Easy)
1. Read: [SWAGGER_TESTING_GUIDE.md](SWAGGER_TESTING_GUIDE.md)
2. Open: http://localhost:8000/docs
3. Follow step-by-step guide
4. Test each endpoint visually
5. See responses in real-time

### Path 2: Curl Commands (Terminal)
1. Read: [API_TESTING_GUIDE.md](API_TESTING_GUIDE.md)
2. Copy curl commands
3. Run in terminal
4. Parse JSON responses

### Path 3: Postman (Advanced)
1. Read: [API_TESTING_GUIDE.md](API_TESTING_GUIDE.md)
2. Create collection from endpoints
3. Set up variables
4. Run requests and build scenarios
5. Export for team sharing

**Recommendation**: Start with Swagger UI (Path 1) - it's the easiest!

---

## 💾 Database Schema

All data persists in PostgreSQL:

```
users
├── id, email, full_name, hashed_password, role, created_at

documents
├── id, filename, file_type, storage_path, source_type, uploaded_by, created_at
└─→ document_chunks (1:many)
    ├── id, document_id, chunk_index, content, source, created_at

chat_messages
├── id, user_id, question, answer, source, confidence, created_at
└─→ users (many:1)

unresolved_questions
├── id, user_id, question, status, admin_response, created_at, resolved_at
└─→ users (many:1)

faq_memory
├── id, question, answer, source, created_at

website_sources
├── id, url, status, created_at

Vector DB (ChromaDB):
├── Embeddings for all chunks
├── Metadata (source, document_id)
└── Used for semantic search
```

---

## 🚨 Common Questions

**Q: How do I know which token to use?**
A: Read the endpoint description. If it says "Admin only", use admin token. Otherwise, either works.

**Q: What if my question doesn't get answered?**
A: The AI saves it to `unresolved_questions` table. Admin reviews and responds via `/admin/respond`.

**Q: How are answers generated?**
A: RAG pipeline: question → embeddings → search ChromaDB → retrieve context → send to LLM with strict prompt → answer based ONLY on retrieved context.

**Q: Can I test without Swagger?**
A: Yes! Use curl commands from [API_TESTING_GUIDE.md](API_TESTING_GUIDE.md) or import into Postman.

**Q: Where are my uploaded files stored?**
A: In the `uploads/` folder in backend directory.

**Q: How do I know if an endpoint worked?**
A: Check the HTTP status code:
- 200/201 = Success ✅
- 4xx = Client error (check your request)
- 5xx = Server error (check logs)

---

## 📞 Support

If you encounter issues:

1. Check [QUICK_START.md](QUICK_START.md) troubleshooting
2. Check [SWAGGER_TESTING_GUIDE.md](SWAGGER_TESTING_GUIDE.md) error section
3. Check [API_DOCUMENTATION.md](API_DOCUMENTATION.md) error codes
4. Check backend logs in terminal

---

## 📊 Success Criteria

You'll know everything is working when:

✅ All 13 endpoints respond with correct status codes
✅ Registration and login work
✅ File upload stores data in DB
✅ Chat questions get intelligent responses
✅ Admin can respond to unresolved questions
✅ Responses are added to FAQ memory automatically
✅ Analytics show correct counts
✅ Error cases return proper error codes

---

**Ready to test? Start with:** [SWAGGER_TESTING_GUIDE.md](SWAGGER_TESTING_GUIDE.md) 🚀

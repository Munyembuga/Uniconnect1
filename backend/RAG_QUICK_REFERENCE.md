# RAG System - Quick Reference Guide

## File Changes Made

### 1. **Document Model** (`app/models/document.py`)
- ✅ Added `status` field: `processing`, `completed`, `failed`

### 2. **Text Processing** (`app/utils/text.py`)
- ✅ Improved chunking: Paragraph & sentence-aware splitting
- ✅ 800-char chunks with 120-char overlap
- ✅ Better context preservation

### 3. **Embedding Service** (`app/ai/embedding_service.py`)
- ✅ Enhanced semantic feature extraction
- ✅ TF-IDF-like word weighting
- ✅ Better cosine similarity calculations
- ✅ L2 normalization

### 4. **Document Upload API** (`app/api/documents.py`)
- ✅ **CRITICAL**: Moved embedding to synchronous processing (removed background task)
- ✅ Added comprehensive error handling
- ✅ Status updates: `processing` → `completed` or `failed`
- ✅ Added logging at each step
- ✅ Updated `list_documents` to use DB status field

## Key Architecture Changes

### Before (Broken)
```
Upload → Save to DB → Queue background task → Return "processing"
                           ↓ (async)
                    Generate embeddings → Unindexed period
                    
Student asks Q → May not find answer yet
```

### After (Fixed)
```
Upload → Save to DB → Generate embeddings → Index immediately → Return "completed"
                            (synchronous)
                            
Student asks Q → Document fully indexed → Always finds answers
```

## Configuration Defaults

```
confidence_threshold: 0.3      # Min confidence to answer (adjust 0.1-0.5)
chunk_size: 800                # Characters per chunk
chunk_overlap: 120             # Overlap between chunks
embedding_dim: 384             # Embedding vector size
ai_provider: "openai"          # or "gemini"
llm_temperature: 0.1           # Lower = more deterministic
max_upload_size: 10 MB
```

## Endpoints Summary

| Endpoint | Method | Role | Status Field |
|----------|--------|------|--------------|
| /documents/upload | POST | admin | Returns status immediately |
| /documents | GET | admin | Shows document status |
| /documents/{id} | DELETE | admin | - |
| /chat/ask | POST | student | Uses indexed docs |
| /chat/history | GET | student | - |
| /admin/unresolved | GET | admin | - |
| /admin/respond | POST | admin | Adds to index |
| /admin/analytics | GET | admin | - |

## Testing Checklist

```
[ ] Document uploaded successfully
[ ] Response shows status="completed" (NOT "processing")
[ ] Can immediately ask questions about document
[ ] Answers match document content
[ ] Confidence scores are reasonable (0.3-0.9)
[ ] Chat history shows all conversations
[ ] Admin can respond to unresolved questions
[ ] Student can see admin responses
[ ] Unresolved questions are tracked
```

## Common Commands

### Upload & Check Status
```bash
# Upload document
curl -X POST http://localhost:8000/documents/upload \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -F "file=@document.pdf"

# List documents
curl http://localhost:8000/documents \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

### Ask Question & Get Answer
```bash
curl -X POST http://localhost:8000/chat/ask \
  -H "Authorization: Bearer $STUDENT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the deadline?"}'
```

### Check Admin Queue
```bash
curl http://localhost:8000/admin/unresolved \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

## Database Reset

If documents aren't working after code changes:

```bash
# Option 1: Remove SQLite database
rm backend/app.db

# Option 2: Using SQLAlchemy directly in Python
from app.db.base import Base
from app.db.session import engine
import asyncio

async def reset():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

asyncio.run(reset())
```

## Debugging

### Check Backend Logs
```
[Document upload ID: 1, Status: processing]
[Extracting text from PDF...]
[Created 15 document chunks]
[Generating embeddings for 15 chunks...]
[Generated 15 embeddings]
[Added 15 chunks to vector store]
[Document ID 1 status updated to: completed]
```

### Check Vector Store
```python
from app.ai.vector_service import get_vector_service

vs = get_vector_service()
print(f"Total chunks indexed: {len(vs.ids_list)}")
print(f"Document 1 indexed: {vs.has_document(1)}")

# Search
results = vs.search(query_embedding, top_k=5)
print(f"Found {len(results['documents'][0])} chunks")
```

### Test RAG Directly
```python
from app.services.rag_service import RAGService
from app.models.user import User

rag = RAGService()
question = "What is the deadline?"

# Mock user
user = User(id=1, email="test@test.com", role="student")

result = await rag.ask(db, user, question)
print(f"Answer: {result.answer}")
print(f"Confidence: {result.confidence}")
print(f"Source: {result.source}")
```

## Performance Targets

| Operation | Target | Notes |
|-----------|--------|-------|
| Upload 1MB | <5 sec | Includes embedding |
| Generate 100 embeds | ~1 sec | CPU-bound |
| Search 1000 chunks | <100ms | Must be fast |
| LLM answer generation | 2-10 sec | Network dependent |
| Cache hit | <50ms | Instant |

## Monitoring & Alerts

Set up alerts for:
- ✅ Document status = "failed"
- ✅ Too many unresolved questions (>50%)
- ✅ Low average confidence scores (<0.4)
- ✅ Document upload failures
- ✅ Vector store size (memory usage)

## Next Steps

1. **Test thoroughly** with the testing guide
2. **Monitor** confidence scores and adjust threshold if needed
3. **Integrate real embeddings** (sentence-transformers)
4. **Add ChromaDB** for persistence
5. **Deploy** to production
6. **Gather metrics** on answer accuracy

## Support

For issues:
1. Check RAG_TESTING_GUIDE.md for troubleshooting
2. Check backend logs for errors
3. Verify database status with analytics endpoint
4. Reset database if needed
5. Review RAG_ARCHITECTURE_FIXED.md for details

# UniConnectAI Backend (FastAPI + PostgreSQL + ChromaDB)

Production-style FastAPI backend for an AI-powered student support chatbot using RAG. The assistant answers only from indexed knowledge sources (documents, website sources, and admin FAQ memory).

## Features

- JWT authentication with role-based access (`admin`, `student`)
- Document ingestion: PDF, DOCX, TXT
- Website source ingestion and scraping
- RAG pipeline with ChromaDB + Sentence Transformers
- Switchable LLM provider via env:
  - `AI_PROVIDER=openai`
  - `AI_PROVIDER=gemini`
- Unresolved question queue for admin review
- Admin manual response indexing into FAQ memory
- Semantic duplicate question detection
- Chat history and analytics
- Rate limiting, input sanitization, error handling, and logging
- Async SQLAlchemy + PostgreSQL
- Docker-ready deployment

## Project Structure

```
backend/
├── app/
│   ├── ai/
│   │   ├── embedding_service.py
│   │   ├── llm_service.py
│   │   └── vector_service.py
│   ├── api/
│   │   ├── admin.py
│   │   ├── auth.py
│   │   ├── chat.py
│   │   ├── dependencies.py
│   │   ├── documents.py
│   │   ├── router.py
│   │   └── sources.py
│   ├── core/
│   │   ├── config.py
│   │   ├── logging_config.py
│   │   └── security.py
│   ├── db/
│   │   ├── base.py
│   │   ├── init_db.py
│   │   └── session.py
│   ├── middleware/
│   │   ├── error_handler.py
│   │   └── rate_limit.py
│   ├── models/
│   │   ├── chat.py
│   │   ├── document.py
│   │   ├── faq.py
│   │   ├── user.py
│   │   └── website_source.py
│   ├── schemas/
│   │   ├── admin.py
│   │   ├── auth.py
│   │   ├── chat.py
│   │   ├── document.py
│   │   └── source.py
│   ├── services/
│   │   ├── document_service.py
│   │   ├── nlp_service.py
│   │   ├── rag_service.py
│   │   └── website_scraper.py
│   ├── utils/
│   │   ├── pagination.py
│   │   └── text.py
│   └── main.py
├── chroma_db/
├── uploads/
├── Dockerfile
├── docker-compose.yml
├── main.py
├── requirements.txt
└── .env.example
```

## Database Tables

- `users`
- `documents`
- `document_chunks`
- `chat_messages`
- `unresolved_questions`
- `faq_memory`
- `website_sources`

## API Endpoints

### Auth
- `POST /auth/register`
- `POST /auth/login`

### Chat
- `POST /chat/ask`
- `GET /chat/history`

### Documents (Admin)
- `POST /documents/upload`
- `GET /documents`
- `DELETE /documents/{id}`

### Website Sources (Admin)
- `POST /sources/website`
- `GET /sources/website`

### Admin
- `GET /admin/unresolved`
- `POST /admin/respond`
- `GET /admin/analytics`

## Local Setup

1. Create and activate virtual env:

```bash
python -m venv .venv
.venv\\Scripts\\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy env file:

```bash
copy .env.example .env
```

4. Update `.env` values:
- `DATABASE_URL`
- `JWT_SECRET_KEY`
- `AI_PROVIDER`
- `OPENAI_API_KEY` or `GEMINI_API_KEY`

If you want the easiest local run, leave `DATABASE_URL` at the SQLite default from `.env.example`. PostgreSQL is still supported if you want to point the app at a server later.

5. Start PostgreSQL (local or Docker).

6. Run API:

```bash
uvicorn main:app --reload
```

If you are starting from scratch on Windows, this is usually enough after copying `.env.example` to `.env` and installing dependencies.

7. Open docs:
- `http://localhost:8000/docs`

## Docker Run

```bash
docker compose up --build
```

## Deployment Notes

### Railway
- Add PostgreSQL service in Railway.
- Set all env variables from `.env.example`.
- Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`

### Render
- Create Web Service from repository.
- Add managed PostgreSQL and configure `DATABASE_URL`.
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`

### VPS
- Use Docker Compose for quickest production setup.
- Put Nginx reverse proxy in front of the API.
- Use HTTPS with Let's Encrypt.

## Security Checklist

- Do not hardcode API keys in source code.
- Use strong JWT secret in production.
- Restrict `CORS_ORIGINS`.
- Keep `DEBUG=false` in production.
- Rotate credentials if leaked.

## RAG Flow

1. Ingest source (document or website)
2. Extract/clean text
3. Chunk text
4. Generate embeddings (`sentence-transformers`)
5. Store embeddings in ChromaDB
6. On question:
   - Embed query
   - Retrieve top chunks from Chroma
   - Build grounded context
   - Ask OpenAI or Gemini with strict prompt
7. If confidence low:
   - Save to `unresolved_questions`
   - Return fallback response for admin review

# RAG Fix - Before & After Code Comparison

This document shows the specific code changes made to fix the RAG pipeline.

---

## Change 1: Document Model - Add Status Field

### BEFORE (Broken)
```python
class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_type: Mapped[str] = mapped_column(String(50), nullable=False)
    storage_path: Mapped[str] = mapped_column(String(500), nullable=False)
    source_type: Mapped[str] = mapped_column(String(50), default="upload", nullable=False)
    uploaded_by: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # No status field!
```

### AFTER (Fixed) ✅
```python
class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_type: Mapped[str] = mapped_column(String(50), nullable=False)
    storage_path: Mapped[str] = mapped_column(String(500), nullable=False)
    source_type: Mapped[str] = mapped_column(String(50), default="upload", nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="processing", nullable=False)  # ← NEW
    uploaded_by: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
```

**Impact**: Can now track document processing status (processing → completed → failed)

---

## Change 2: Text Chunking - Better Algorithm

### BEFORE (Broken)
```python
def split_into_chunks(text: str, chunk_size: int = 800, overlap: int = 120) -> list[str]:
    if not text:
        return []

    text = sanitize_text(text)
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(len(text), start + chunk_size)
        chunks.append(text[start:end])  # ← Breaks sentences!
        if end == len(text):
            break
        start = max(0, end - overlap)
    return chunks
```

**Problem**: Byte-based splitting breaks sentences and loses context.

### AFTER (Fixed) ✅
```python
def split_into_chunks(text: str, chunk_size: int = 800, overlap: int = 120) -> list[str]:
    """Split text into overlapping chunks with sentence-aware boundaries."""
    if not text:
        return []

    text = sanitize_text(text)
    
    # First, split by paragraphs (double newlines or numbered items)
    paragraphs = re.split(r'\n\n+|\n(?=\d+\.|[A-Z])', text)
    paragraphs = [p.strip() for p in paragraphs if p.strip()]
    
    chunks: list[str] = []
    current_chunk = ""
    
    for paragraph in paragraphs:
        # Split long paragraphs into sentences
        sentences = re.split(r'(?<=[.!?])\s+', paragraph)
        
        for sentence in sentences:
            test_chunk = current_chunk + " " + sentence if current_chunk else sentence
            
            if len(test_chunk) <= chunk_size:
                current_chunk = test_chunk.strip()
            else:
                if current_chunk:
                    chunks.append(current_chunk)
                current_chunk = sentence.strip()
                
                # If a single sentence is too long, force split it
                if len(current_chunk) > chunk_size:
                    # ... handle long sentences ...
    
    # Add overlap between chunks
    if len(chunks) > 1 and overlap > 0:
        overlapped_chunks = [chunks[0]]
        for i in range(1, len(chunks)):
            prev_chunk = chunks[i-1]
            current = chunks[i]
            if len(prev_chunk) >= overlap:
                overlap_text = prev_chunk[-overlap:]
                overlapped_chunks.append(overlap_text + " " + current)
            else:
                overlapped_chunks.append(current)
        return overlapped_chunks
    
    return chunks
```

**Impact**: Sentences stay intact, context preserved, better semantic matching

---

## Change 3: Document Upload - Synchronous Processing (CRITICAL!)

### BEFORE (Broken) ⚠️
```python
@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    background_tasks: BackgroundTasks,  # ← Background processing!
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_admin_user),
) -> DocumentResponse:
    try:
        ext = document_service.validate_file(file.filename or "")
        data = await file.read()
        path = document_service.persist_upload(file.filename or "document", data)
        text = document_service.extract_text(path, ext)
        chunks = split_into_chunks(text)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    document = Document(
        filename=file.filename or Path(path).name,
        file_type=ext.lstrip("."),
        storage_path=path,
        source_type="upload",
        uploaded_by=admin_user.id,
    )
    db.add(document)
    await db.flush()

    # ... prepare chunks ...
    
    db.add_all(db_chunks)
    await db.commit()
    await db.refresh(document)

    # PROBLEM: Background task - embedding happens AFTER response!
    def _process_and_index(chunk_ids, chunk_texts, metadatas):
        try:
            emb = embedding_service.embed_texts(chunk_texts) if chunk_texts else []
            if emb:
                vector_service.add_chunks(chunk_ids, chunk_texts, emb, metadatas)
        except Exception:
            pass

    background_tasks.add_task(_process_and_index, ids, texts, metas)

    # Status is guessed, not confirmed!
    status = "completed" if vector_service.has_document(document.id) else "processing"

    return DocumentResponse(
        id=document.id,
        filename=document.filename,
        file_type=document.file_type,
        source_type=document.source_type,
        status=status,  # ← Returns "processing" - document not yet indexed!
        created_at=document.created_at,
    )
```

**Problem**: 
- Background task means indexing happens AFTER response
- Students ask questions before document is indexed
- Status shows "processing" but should say "completed"

### AFTER (Fixed) ✅
```python
@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_admin_user),
) -> DocumentResponse:
    """Upload a document and immediately process it for RAG indexing."""
    try:
        ext = document_service.validate_file(file.filename or "")
        data = await file.read()
        path = document_service.persist_upload(file.filename or "document", data)
        text = document_service.extract_text(path, ext)
        chunks = split_into_chunks(text)
        
        if not chunks:
            raise ValueError("Document produced no content after processing")
            
    except ValueError as exc:
        logger.error(f"Document upload validation error: {exc}")
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        logger.error(f"Document upload processing error: {exc}")
        raise HTTPException(status_code=500, detail="Failed to process document")

    # Create document record with status="processing"
    document = Document(
        filename=file.filename or Path(path).name,
        file_type=ext.lstrip("."),
        storage_path=path,
        source_type="upload",
        uploaded_by=admin_user.id,
        status="processing",  # ← Start with processing
    )
    db.add(document)
    await db.flush()  # Get the document ID
    
    logger.info(f"Created document record {document.id} with {len(chunks)} chunks")

    # Prepare chunk data
    db_chunks: list[DocumentChunk] = []
    chunk_ids: list[str] = []
    chunk_texts: list[str] = []
    chunk_metas: list[dict[str, str]] = []

    for idx, chunk in enumerate(chunks):
        db_chunk = DocumentChunk(
            document_id=document.id,
            chunk_index=idx,
            content=chunk,
            source=document.filename,
        )
        db_chunks.append(db_chunk)
        chunk_ids.append(f"doc_{document.id}_{idx}")
        chunk_texts.append(chunk)
        chunk_metas.append({"source": document.filename, "document_id": str(document.id)})

    # Save chunks to database
    db.add_all(db_chunks)
    await db.commit()
    logger.info(f"Saved {len(db_chunks)} chunks to database for document {document.id}")

    # Generate embeddings SYNCHRONOUSLY (CRITICAL FIX!)
    try:
        logger.info(f"Generating embeddings for {len(chunk_texts)} chunks...")
        embeddings = embedding_service.embed_texts(chunk_texts)  # ← SYNC, not async
        logger.info(f"Generated {len(embeddings)} embeddings")
        
        # Add to vector store
        vector_service.add_chunks(chunk_ids, chunk_texts, embeddings, chunk_metas)
        logger.info(f"Added {len(chunk_ids)} chunks to vector store")
        
        # Update document status to completed
        document.status = "completed"  # ← NOW it's complete!
        await db.commit()
        logger.info(f"Document {document.id} status updated to: completed")
        
    except Exception as exc:
        logger.error(f"Failed to embed/index document {document.id}: {exc}")
        document.status = "failed"  # ← Mark as failed if error
        await db.commit()
        raise HTTPException(
            status_code=500,
            detail=f"Document uploaded but failed to process embeddings: {str(exc)}"
        )

    await db.refresh(document)
    
    logger.info(f"Document upload complete. ID: {document.id}, Status: {document.status}")

    return DocumentResponse(
        id=document.id,
        filename=document.filename,
        file_type=document.file_type,
        source_type=document.source_type,
        status=document.status,  # ← Returns "completed" when done!
        created_at=document.created_at,
    )
```

**Impact**: 
- ✅ Embedding is SYNCHRONOUS - response waits for completion
- ✅ Status is "completed" when endpoint returns
- ✅ Document immediately searchable
- ✅ Better error handling with meaningful messages
- ✅ Comprehensive logging for debugging

---

## Change 4: Embedding Service - Better Semantics

### BEFORE (Broken)
```python
class EmbeddingService:
    """Mock embedding service that generates consistent embeddings based on text content."""
    
    def __init__(self) -> None:
        self.embedding_dim = 384
        self.seed = 42

    def _extract_keywords(self, text: str) -> set[str]:
        """Extract important keywords from text for better embedding."""
        words = set()
        for word in text.lower().split():
            clean_word = ''.join(c for c in word if c.isalnum())
            if len(clean_word) > 3:
                words.add(clean_word)
        return words

    def _generate_embedding(self, text: str) -> list[float]:
        """Generate embedding based on text content using keyword-based approach."""
        hash_obj = hashlib.sha256(text.encode())
        hash_int = int(hash_obj.hexdigest(), 16)
        random.seed((hash_int + self.seed) % (2**31))
        
        vector = [random.gauss(0, 0.1) for _ in range(self.embedding_dim)]
        
        keywords = self._extract_keywords(text)
        for idx, keyword in enumerate(keywords):
            kw_hash = int(hashlib.md5(keyword.encode()).hexdigest(), 16)
            for i in range(5):
                dim = (kw_hash + i) % self.embedding_dim
                vector[dim] += 0.5  # ← Same boost for all keywords
        
        # Normalize
        norm = sum(x**2 for x in vector) ** 0.5
        if norm > 0:
            vector = [x / norm for x in vector]
        
        return vector
```

**Problem**: All keywords get same weight, doesn't distinguish important words.

### AFTER (Fixed) ✅
```python
class EmbeddingService:
    """Enhanced embedding service that generates semantically meaningful embeddings."""
    
    def __init__(self) -> None:
        self.embedding_dim = 384
        self.seed = 42

    def _extract_meaningful_features(self, text: str) -> dict[str, float]:
        """Extract meaningful linguistic features from text."""
        features = {}
        text_lower = text.lower()
        
        # Extract words and their TF-IDF-like importance
        words = text_lower.split()
        word_counts = {}
        for word in words:
            clean_word = ''.join(c for c in word if c.isalnum())
            if len(clean_word) > 2:
                word_counts[clean_word] = word_counts.get(clean_word, 0) + 1
        
        # Normalize by text length (TF-IDF style)
        total_words = sum(word_counts.values())
        for word, count in word_counts.items():
            features[word] = count / total_words if total_words > 0 else 0  # ← Different weights!
        
        return features

    def _get_word_hash_distributions(self, words: dict[str, float]) -> list[float]:
        """Convert word features to embedding dimensions using consistent hashing."""
        embedding = [0.0] * self.embedding_dim
        
        for word, weight in words.items():  # ← Use the weight!
            hash_obj = hashlib.md5(word.encode())
            hash_int = int(hash_obj.hexdigest(), 16)
            
            # Distribute word influence across multiple dimensions
            num_dims = max(1, int(math.sqrt(self.embedding_dim)))
            for i in range(num_dims):
                dim_idx = (hash_int + i) % self.embedding_dim
                # Add weighted component (uses word frequency!)
                embedding[dim_idx] += weight * math.sin((hash_int + i) / self.embedding_dim * 2 * math.pi)
        
        return embedding

    def _generate_embedding(self, text: str) -> list[float]:
        """Generate embedding based on text content using feature extraction."""
        if not text or len(text.strip()) == 0:
            return [0.0] * self.embedding_dim
        
        # Use text hash to seed for reproducibility
        hash_obj = hashlib.sha256(text.encode())
        hash_int = int(hash_obj.hexdigest(), 16)
        random.seed((hash_int + self.seed) % (2**31))
        
        # Generate base embedding
        base_vector = [random.gauss(0, 0.05) for _ in range(self.embedding_dim)]
        
        # Extract features and add them
        features = self._extract_meaningful_features(text)
        feature_vector = self._get_word_hash_distributions(features)
        
        # Combine (weighted towards features)
        embedding = [
            0.4 * base_vector[i] + 0.6 * feature_vector[i]  # ← Better combination
            for i in range(self.embedding_dim)
        ]
        
        # L2 normalization for consistent similarity scores
        norm = math.sqrt(sum(x**2 for x in embedding))
        if norm > 0:
            embedding = [x / norm for x in embedding]
        else:
            embedding = [1.0 / math.sqrt(self.embedding_dim)] * self.embedding_dim
        
        return embedding
```

**Impact**: 
- ✅ Words weighted by importance (TF-IDF style)
- ✅ Frequent words have more influence
- ✅ Better semantic similarity scores
- ✅ More stable normalization

---

## Change 5: List Documents - Use Database Status

### BEFORE (Broken)
```python
async def list_documents(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_admin_user),
) -> list[DocumentResponse]:
    _ = admin_user
    offset, limit = paginate(page, size)
    stmt = select(Document).order_by(desc(Document.created_at)).offset(offset).limit(limit)
    result = await db.execute(stmt)
    docs = list(result.scalars().all())
    responses: list[DocumentResponse] = []
    for d in docs:
        # Check vector store instead of database!
        status = "completed" if vector_service.has_document(d.id) else "processing"
        responses.append(DocumentResponse(
            id=d.id,
            filename=d.filename,
            file_type=d.file_type,
            source_type=d.source_type,
            status=status,  # ← Unreliable!
            created_at=d.created_at,
        ))
    return responses
```

**Problem**: Relies on vector service which may not be initialized.

### AFTER (Fixed) ✅
```python
async def list_documents(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_admin_user),
) -> list[DocumentResponse]:
    _ = admin_user
    offset, limit = paginate(page, size)
    stmt = select(Document).order_by(desc(Document.created_at)).offset(offset).limit(limit)
    result = await db.execute(stmt)
    docs = list(result.scalars().all())
    
    responses: list[DocumentResponse] = []
    for d in docs:
        responses.append(DocumentResponse(
            id=d.id,
            filename=d.filename,
            file_type=d.file_type,
            source_type=d.source_type,
            status=d.status,  # ← Use database field directly!
            created_at=d.created_at,
        ))
    return responses
```

**Impact**: 
- ✅ Status comes from authoritative source (database)
- ✅ No guessing or checking external systems
- ✅ Reliable status reporting

---

## Summary of Changes

| Component | Issue | Fix |
|-----------|-------|-----|
| Document Model | No status field | Added status field |
| Text Chunking | Breaks sentences | Paragraph & sentence-aware |
| Document Upload | Async processing | Synchronous embedding |
| Error Handling | No error tracking | Comprehensive try-catch |
| Embeddings | Poor semantics | TF-IDF weighting |
| Status Report | Unreliable | Use database field |
| Logging | No visibility | Added detailed logs |

All changes ensure documents are fully indexed before upload completes, so students can immediately ask questions!

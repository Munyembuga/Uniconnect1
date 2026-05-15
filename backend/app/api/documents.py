from pathlib import Path
import logging

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.embedding_service import get_embedding_service
from app.ai.vector_service import get_vector_service
from app.api.dependencies import get_admin_user
from app.db.session import get_db
from app.models.document import Document, DocumentChunk
from app.models.user import User
from app.schemas.document import DocumentResponse
from app.services.document_service import DocumentService
from app.utils.pagination import paginate
from app.utils.text import split_into_chunks

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/documents", tags=["Documents"])


document_service = DocumentService()
embedding_service = get_embedding_service()
vector_service = get_vector_service()


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_admin_user),
) -> DocumentResponse:
    """Upload a document and immediately process it for RAG indexing."""
    try:
        logger.info(f"Starting upload for file: {file.filename}")
        ext = document_service.validate_file(file.filename or "")
        logger.info(f"File type validated: {ext}")
        
        data = await file.read()
        logger.info(f"File read successfully: {len(data)} bytes")
        
        path = document_service.persist_upload(file.filename or "document", data)
        logger.info(f"File persisted to: {path}")
        
        text = document_service.extract_text(path, ext)
        logger.info(f"Text extracted: {len(text)} characters")
        
        if not text or len(text.strip()) == 0:
            raise ValueError(f"No readable text found in document (0 characters after extraction)")
        
        chunks = split_into_chunks(text)
        logger.info(f"Text split into {len(chunks)} chunks")
        
        if not chunks:
            raise ValueError(f"Document text could not be split into chunks (text length: {len(text)} chars)")
            
    except ValueError as exc:
        logger.error(f"Document upload validation error: {exc}")
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        logger.error(f"Document upload processing error: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to process document: {str(exc)}")

    # Create document record
    document = Document(
        filename=file.filename or Path(path).name,
        file_type=ext.lstrip("."),
        storage_path=path,
        source_type="upload",
        uploaded_by=admin_user.id,
        status="processing",
    )
    db.add(document)
    await db.flush()  # Get the document ID
    
    logger.info(f"Created document record {document.id} with {len(chunks)} chunks")

    # Prepare chunk data for database and vector store
    db_chunks: list[DocumentChunk] = []
    chunk_ids: list[str] = []
    chunk_texts: list[str] = []
    chunk_metas: list[dict[str, str]] = []

    for idx, chunk in enumerate(chunks):
        if chunk and len(chunk.strip()) > 0:  # Only add non-empty chunks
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

    if not db_chunks:
        logger.error(f"No valid chunks found after filtering empty chunks")
        raise HTTPException(status_code=400, detail="Document contains no readable content")

    # Save chunks to database
    db.add_all(db_chunks)
    await db.commit()
    logger.info(f"Saved {len(db_chunks)} chunks to database for document {document.id}")

    # Generate embeddings SYNCHRONOUSLY
    try:
        logger.info(f"Generating embeddings for {len(chunk_texts)} chunks...")
        embeddings = embedding_service.embed_texts(chunk_texts)
        logger.info(f"Generated {len(embeddings)} embeddings")
        
        # Add to vector store
        vector_service.add_chunks(chunk_ids, chunk_texts, embeddings, chunk_metas)
        logger.info(f"Added {len(chunk_ids)} chunks to vector store")
        
        # Update document status to completed
        document.status = "completed"
        await db.commit()
        logger.info(f"Document {document.id} status updated to: completed")
        
    except Exception as exc:
        logger.error(f"Failed to embed/index document {document.id}: {exc}", exc_info=True)
        document.status = "failed"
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
        status=document.status,
        created_at=document.created_at,
    )


@router.get("", response_model=list[DocumentResponse])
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
        # Use status from database, default to "completed" if None (for old documents)
        status = d.status if hasattr(d, 'status') and d.status else "completed"
        responses.append(DocumentResponse(
            id=d.id,
            filename=d.filename,
            file_type=d.file_type,
            source_type=d.source_type,
            status=status,
            created_at=d.created_at,
        ))
    return responses


@router.delete("/{document_id}")
async def delete_document(
    document_id: int,
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_admin_user),
) -> dict[str, str]:
    _ = admin_user
    result = await db.execute(select(Document).where(Document.id == document_id))
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    vector_service.delete_by_source(document.filename)
    await db.delete(document)
    await db.commit()
    return {"message": "Document deleted"}

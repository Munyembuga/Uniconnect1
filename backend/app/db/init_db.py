from sqlalchemy import select, text as sql_text
import logging

from app.ai.embedding_service import get_embedding_service
from app.ai.vector_service import get_vector_service
from app.db.base import Base
from app.db.session import engine
from app.models import all_models  # noqa: F401
from app.models.document import DocumentChunk

logger = logging.getLogger(__name__)


async def init_db() -> None:
    """Initialize database, creating tables and running migrations."""
    async with engine.begin() as conn:
        # Create all tables from models
        await conn.run_sync(Base.metadata.create_all)
        
        # Run migrations for existing databases
        await _migrate_add_status_column(conn)
    
    # Load all document chunks into vector store on startup
    await _load_chunks_to_vector_store()


async def _migrate_add_status_column(conn) -> None:
    """Add status column to documents table if it doesn't exist."""
    try:
        # Check if status column exists
        result = await conn.execute(sql_text(
            "SELECT COUNT(*) FROM pragma_table_info('documents') WHERE name='status'"
        ))
        column_exists = result.scalar() > 0
        
        if not column_exists:
            logger.info("Adding 'status' column to documents table...")
            await conn.execute(sql_text(
                "ALTER TABLE documents ADD COLUMN status VARCHAR(50) DEFAULT 'processing' NOT NULL"
            ))
            logger.info("Successfully added 'status' column")
    except Exception as e:
        # SQLite might fail differently, try PostgreSQL syntax
        try:
            result = await conn.execute(sql_text(
                "SELECT 1 FROM information_schema.columns WHERE table_name='documents' AND column_name='status'"
            ))
            if result.scalar() is None:
                logger.info("Adding 'status' column to documents table...")
                await conn.execute(sql_text(
                    "ALTER TABLE documents ADD COLUMN status VARCHAR(50) DEFAULT 'processing' NOT NULL"
                ))
                logger.info("Successfully added 'status' column")
        except Exception as e2:
            logger.warning(f"Could not add status column (may already exist): {e2}")


async def _load_chunks_to_vector_store() -> None:
    """Load all document chunks from database into the vector store."""
    from app.db.session import AsyncSessionLocal
    
    async with AsyncSessionLocal() as db:
        # Fetch all document chunks
        result = await db.execute(select(DocumentChunk))
        chunks = result.scalars().all()
        
        if not chunks:
            return
        
        # Get services
        embedding_service = get_embedding_service()
        vector_service = get_vector_service()
        
        # Prepare data for vector store
        chunk_ids = [f"doc_{chunk.document_id}_{chunk.chunk_index}" for chunk in chunks]
        texts = [chunk.content for chunk in chunks]
        metadatas = [{"source": chunk.source, "document_id": str(chunk.document_id)} for chunk in chunks]
        
        # Generate embeddings
        embeddings = embedding_service.embed_texts(texts)
        
        # Add to vector store
        vector_service.add_chunks(chunk_ids, texts, embeddings, metadatas)

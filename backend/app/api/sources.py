import httpx

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.embedding_service import get_embedding_service
from app.ai.vector_service import get_vector_service
from app.api.dependencies import get_admin_user
from app.db.session import get_db
from app.models.document import Document, DocumentChunk
from app.models.user import User
from app.models.website_source import WebsiteSource
from app.schemas.source import WebsiteSourceCreate, WebsiteSourceResponse
from app.services.website_scraper import WebsiteScraper
from app.utils.text import split_into_chunks


router = APIRouter(prefix="/sources/website", tags=["Website Sources"])


scraper = WebsiteScraper()
embedding_service = get_embedding_service()
vector_service = get_vector_service()


@router.post("", response_model=WebsiteSourceResponse)
async def add_website_source(
    payload: WebsiteSourceCreate,
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_admin_user),
) -> WebsiteSourceResponse:
    _ = admin_user
    existing = await db.execute(select(WebsiteSource).where(WebsiteSource.url == str(payload.url)))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Website source already exists")

    try:
        text = await scraper.scrape(str(payload.url))
    except httpx.HTTPError:
        raise HTTPException(status_code=400, detail="Unable to fetch website content")

    chunks = split_into_chunks(text)

    source = WebsiteSource(url=str(payload.url), status="indexed")
    db.add(source)
    await db.flush()

    document = Document(
        filename=str(payload.url),
        file_type="url",
        storage_path=str(payload.url),
        source_type="website",
        uploaded_by=admin_user.id,
    )
    db.add(document)
    await db.flush()

    ids: list[str] = []
    texts: list[str] = []
    metas: list[dict[str, str]] = []
    db_chunks: list[DocumentChunk] = []

    for idx, chunk in enumerate(chunks):
        db_chunks.append(
            DocumentChunk(document_id=document.id, chunk_index=idx, content=chunk, source=document.filename)
        )
        ids.append(f"web_{source.id}_{idx}")
        texts.append(chunk)
        metas.append({"source": document.filename, "document_id": str(document.id)})

    db.add_all(db_chunks)
    embeddings = embedding_service.embed_texts(texts) if texts else []
    if embeddings:
        vector_service.add_chunks(ids, texts, embeddings, metas)

    await db.commit()
    await db.refresh(source)
    return source


@router.get("", response_model=list[WebsiteSourceResponse])
async def list_website_sources(
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_admin_user),
) -> list[WebsiteSourceResponse]:
    _ = admin_user
    result = await db.execute(select(WebsiteSource).order_by(desc(WebsiteSource.created_at)))
    return list(result.scalars().all())

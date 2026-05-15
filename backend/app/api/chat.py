from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.middleware.rate_limit import limiter
from app.models.chat import ChatMessage
from app.models.user import User
from app.schemas.chat import AskRequest, AskResponse, ChatHistoryItem
from app.services.rag_service import get_rag_service
from app.utils.pagination import paginate


router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/ask", response_model=AskResponse)
@limiter.limit("30/minute")
async def ask_question(
    request: Request,
    payload: AskRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AskResponse:
    _ = request
    rag_service = get_rag_service()
    result = await rag_service.ask(db=db, user=current_user, question=payload.question)
    return AskResponse(
        answer=result.answer,
        confidence=result.confidence,
        source=result.source,
        unresolved=result.unresolved,
    )


@router.get("/history", response_model=list[ChatHistoryItem])
async def get_history(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[ChatHistoryItem]:
    offset, limit = paginate(page, size)
    stmt = (
        select(ChatMessage)
        .where(ChatMessage.user_id == current_user.id)
        .order_by(desc(ChatMessage.created_at))
        .offset(offset)
        .limit(limit)
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())

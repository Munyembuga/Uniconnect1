from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_admin_user
from app.db.session import get_db
from app.models.chat import ChatMessage, UnresolvedQuestion
from app.models.document import Document
from app.models.user import User
from app.schemas.admin import AdminRespondRequest, AdminUnresolvedItem, AnalyticsResponse
from app.services.rag_service import get_rag_service


router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/unresolved", response_model=list[AdminUnresolvedItem])
async def get_unresolved(
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_admin_user),
) -> list[AdminUnresolvedItem]:
    _ = admin_user
    result = await db.execute(
        select(UnresolvedQuestion)
        .where(UnresolvedQuestion.status == "pending")
        .order_by(UnresolvedQuestion.created_at.desc())
    )
    return list(result.scalars().all())


@router.post("/respond")
async def respond_unresolved(
    payload: AdminRespondRequest,
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_admin_user),
) -> dict[str, str]:
    _ = admin_user
    result = await db.execute(select(UnresolvedQuestion).where(UnresolvedQuestion.id == payload.unresolved_id))
    unresolved = result.scalar_one_or_none()
    if not unresolved:
        raise HTTPException(status_code=404, detail="Unresolved question not found")

    unresolved.admin_response = payload.response
    unresolved.status = "resolved"
    unresolved.resolved_at = datetime.now(timezone.utc)

    rag = get_rag_service()
    await rag.save_admin_response(db, unresolved.question, payload.response)
    return {"message": "Response saved and indexed"}


@router.get("/analytics", response_model=AnalyticsResponse)
async def analytics(
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_admin_user),
) -> AnalyticsResponse:
    _ = admin_user
    total_users = (await db.execute(select(func.count(User.id)))).scalar_one()
    total_documents = (await db.execute(select(func.count(Document.id)))).scalar_one()
    total_questions = (await db.execute(select(func.count(ChatMessage.id)))).scalar_one()
    unresolved_questions = (
        await db.execute(
            select(func.count(UnresolvedQuestion.id)).where(UnresolvedQuestion.status == "pending")
        )
    ).scalar_one()

    return AnalyticsResponse(
        total_users=total_users,
        total_documents=total_documents,
        total_questions=total_questions,
        unresolved_questions=unresolved_questions,
    )

from datetime import datetime

from pydantic import BaseModel, Field


class AdminUnresolvedItem(BaseModel):
    id: int
    user_id: int
    question: str
    status: str
    admin_response: str | None
    created_at: datetime

    class Config:
        from_attributes = True


class AdminRespondRequest(BaseModel):
    unresolved_id: int
    response: str = Field(min_length=3, max_length=3000)


class AnalyticsResponse(BaseModel):
    total_users: int
    total_documents: int
    total_questions: int
    unresolved_questions: int

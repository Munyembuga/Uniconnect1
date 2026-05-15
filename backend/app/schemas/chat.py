from datetime import datetime

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)


class AskResponse(BaseModel):
    answer: str
    confidence: float
    source: str | None = None
    unresolved: bool = False


class ChatHistoryItem(BaseModel):
    id: int
    question: str
    answer: str
    confidence: float
    source: str | None
    created_at: datetime

    class Config:
        from_attributes = True

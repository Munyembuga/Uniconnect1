from datetime import datetime

from pydantic import BaseModel, HttpUrl


class WebsiteSourceCreate(BaseModel):
    url: HttpUrl


class WebsiteSourceResponse(BaseModel):
    id: int
    url: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

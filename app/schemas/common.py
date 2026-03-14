import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PhotoRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    file_path: str
    content_type: str
    width: int | None = None
    height: int | None = None
    size_bytes: int


class PaginatedResponse(BaseModel):
    page: int
    page_size: int
    total: int


class TimestampedRead(BaseModel):
    created_at: datetime
    updated_at: datetime

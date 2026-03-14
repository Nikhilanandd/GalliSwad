import uuid
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import PaginatedResponse, PhotoRead


class ReviewCreate(BaseModel):
    stall_id: uuid.UUID
    rating: int = Field(ge=1, le=5)
    text_review: str | None = Field(default=None, max_length=1500)
    mentioned_food_item: str | None = Field(default=None, max_length=120)
    latitude: float
    longitude: float
    hygiene_vote: int | None = Field(default=None, ge=1, le=5)


class ReviewRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    stall_id: uuid.UUID
    rating: int
    text_review: str | None = None
    mentioned_food_item: str | None = None
    latitude: float
    longitude: float
    review_date: date
    visit_verified: bool
    hygiene_vote: int | None = None
    trust_score_snapshot: float
    created_at: datetime
    photos: list[PhotoRead] = Field(default_factory=list)


class ReviewListResponse(PaginatedResponse):
    items: list[ReviewRead]

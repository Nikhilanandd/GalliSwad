import uuid

from pydantic import BaseModel, ConfigDict

from app.schemas.stall import StallSummaryRead


class TrailRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    city: str
    description: str
    is_published: bool


class TrailStallRead(BaseModel):
    stop_order: int
    stall: StallSummaryRead


class TrailDetailRead(TrailRead):
    stalls: list[TrailStallRead]

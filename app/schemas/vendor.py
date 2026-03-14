import uuid

from pydantic import BaseModel, ConfigDict

from app.schemas.common import TimestampedRead


class VendorRead(TimestampedRead):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    vendor_name: str
    phone_number: str
    city: str
    is_active: bool


class VendorDashboardRead(BaseModel):
    stall_count: int
    review_count: int
    average_rating: float
    popular_dishes: list[str]
    busy_now_count: int

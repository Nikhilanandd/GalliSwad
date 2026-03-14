import uuid

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import PhotoRead, TimestampedRead


class StallCreate(BaseModel):
    stall_name: str = Field(min_length=2, max_length=150)
    city: str = Field(min_length=2, max_length=80)
    description: str = Field(min_length=10, max_length=2000)
    famous_food_items: list[str] = Field(default_factory=list)
    price_range: str = Field(min_length=3, max_length=20)
    opening_hours: str = Field(min_length=3, max_length=120)
    latitude: float
    longitude: float
    food_category: str = Field(min_length=2, max_length=80)
    photo_urls: list[str] = Field(default_factory=list)


class StallSummaryRead(TimestampedRead):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    vendor_id: uuid.UUID
    stall_name: str
    city: str
    description: str
    famous_food_items: list[str]
    price_range: str
    opening_hours: str
    latitude: float
    longitude: float
    food_category: str
    qr_code_url: str | None = None
    average_rating: float
    review_count: int
    hygiene_score: float
    is_active: bool


class StallRead(StallSummaryRead):
    photos: list[PhotoRead] = Field(default_factory=list)
    popular_dishes: list[str] = Field(default_factory=list)
    crowd_level: str = "low"


class NearbyStallRead(BaseModel):
    id: uuid.UUID
    stall_name: str
    city: str
    food_category: str
    price_range: str
    average_rating: float
    review_count: int
    distance_meters: float


class PopularFoodRead(BaseModel):
    name: str
    mention_count: int


class StallSuggestionCreate(BaseModel):
    stall_name: str = Field(min_length=2, max_length=150)
    vendor_name: str | None = Field(default=None, max_length=120)
    city: str = Field(min_length=2, max_length=80)
    description: str | None = Field(default=None, max_length=2000)
    famous_food_items: list[str] = Field(default_factory=list)
    price_range: str | None = Field(default=None, max_length=20)
    opening_hours: str | None = Field(default=None, max_length=120)
    latitude: float
    longitude: float
    food_category: str | None = Field(default=None, max_length=80)

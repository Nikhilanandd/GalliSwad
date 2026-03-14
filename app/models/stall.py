import uuid

from geoalchemy2 import Geography
from sqlalchemy import Boolean, Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class Stall(TimestampMixin, Base):
    __tablename__ = "stalls"
    __table_args__ = (
        Index("ix_stalls_city_category", "city", "food_category"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    vendor_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("vendors.id", ondelete="CASCADE"), nullable=False, index=True
    )
    stall_name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    city: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    famous_food_items: Mapped[list[str]] = mapped_column(ARRAY(Text), default=list, nullable=False)
    price_range: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    opening_hours: Mapped[str] = mapped_column(String(120), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    location = mapped_column(Geography(geometry_type="POINT", srid=4326, spatial_index=True), nullable=False)
    food_category: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    qr_code_url: Mapped[str | None] = mapped_column(String(255))
    average_rating: Mapped[float] = mapped_column(Float, default=0, nullable=False)
    review_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    hygiene_score: Mapped[float] = mapped_column(Float, default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    vendor = relationship("Vendor", back_populates="stalls")
    photos = relationship("StallPhoto", back_populates="stall", cascade="all, delete-orphan")
    reviews = relationship("Review", back_populates="stall", cascade="all, delete-orphan")
    food_items = relationship("FoodItem", back_populates="stall", cascade="all, delete-orphan")
    trail_links = relationship("TrailStall", back_populates="stall", cascade="all, delete-orphan")
    crowd_stats = relationship("CrowdStat", back_populates="stall", cascade="all, delete-orphan")


class StallPhoto(TimestampMixin, Base):
    __tablename__ = "stall_photos"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    stall_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("stalls.id", ondelete="CASCADE"), nullable=False, index=True
    )
    file_path: Mapped[str] = mapped_column(String(255), nullable=False)
    content_type: Mapped[str] = mapped_column(String(100), nullable=False)
    width: Mapped[int | None] = mapped_column(Integer)
    height: Mapped[int | None] = mapped_column(Integer)
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    stall = relationship("Stall", back_populates="photos")


class FoodItem(TimestampMixin, Base):
    __tablename__ = "food_items"
    __table_args__ = (Index("ix_food_items_stall_name", "stall_id", "name", unique=True),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    stall_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("stalls.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    source: Mapped[str] = mapped_column(String(40), nullable=False, default="vendor")
    mention_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    stall = relationship("Stall", back_populates="food_items")
    mentions = relationship("ReviewFoodMention", back_populates="food_item")

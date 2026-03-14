import uuid
from datetime import date, datetime

from geoalchemy2 import Geography
from sqlalchemy import Date, DateTime, Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class DeviceSession(TimestampMixin, Base):
    __tablename__ = "device_sessions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    device_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    trust_score: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    review_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    blocked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    reviews = relationship("Review", back_populates="device_session")
    stall_suggestions = relationship("StallSuggestion", back_populates="device_session")


class Review(TimestampMixin, Base):
    __tablename__ = "reviews"
    __table_args__ = (
        Index("ux_reviews_device_stall_day", "stall_id", "device_session_id", "review_date", unique=True),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    stall_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("stalls.id", ondelete="CASCADE"), nullable=False, index=True
    )
    device_session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("device_sessions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    text_review: Mapped[str | None] = mapped_column(Text)
    mentioned_food_item: Mapped[str | None] = mapped_column(String(120))
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    review_location = mapped_column(Geography(geometry_type="POINT", srid=4326, spatial_index=True), nullable=False)
    review_date: Mapped[date] = mapped_column(Date, nullable=False)
    visit_verified: Mapped[bool] = mapped_column(default=True, nullable=False)
    hygiene_vote: Mapped[int | None] = mapped_column(Integer)
    trust_score_snapshot: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)

    stall = relationship("Stall", back_populates="reviews")
    device_session = relationship("DeviceSession", back_populates="reviews")
    photos = relationship("ReviewPhoto", back_populates="review", cascade="all, delete-orphan")
    food_mentions = relationship("ReviewFoodMention", back_populates="review", cascade="all, delete-orphan")


class ReviewPhoto(TimestampMixin, Base):
    __tablename__ = "review_photos"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    review_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("reviews.id", ondelete="CASCADE"), nullable=False, index=True
    )
    file_path: Mapped[str] = mapped_column(String(255), nullable=False)
    content_type: Mapped[str] = mapped_column(String(100), nullable=False)
    width: Mapped[int | None] = mapped_column(Integer)
    height: Mapped[int | None] = mapped_column(Integer)
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)

    review = relationship("Review", back_populates="photos")


class ReviewFoodMention(TimestampMixin, Base):
    __tablename__ = "review_food_mentions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    review_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("reviews.id", ondelete="CASCADE"), nullable=False, index=True
    )
    food_item_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("food_items.id", ondelete="SET NULL")
    )
    mentioned_name: Mapped[str] = mapped_column(String(120), nullable=False)

    review = relationship("Review", back_populates="food_mentions")
    food_item = relationship("FoodItem", back_populates="mentions")


class CrowdStat(TimestampMixin, Base):
    __tablename__ = "crowd_stats"
    __table_args__ = (Index("ux_crowd_stats_stall_hour", "stall_id", "hour_bucket", unique=True),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    stall_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("stalls.id", ondelete="CASCADE"), nullable=False, index=True
    )
    hour_bucket: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    review_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    crowd_level: Mapped[str] = mapped_column(String(20), nullable=False, default="low")

    stall = relationship("Stall", back_populates="crowd_stats")

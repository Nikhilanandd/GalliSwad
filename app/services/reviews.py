from datetime import UTC, date, datetime

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.review import CrowdStat, DeviceSession, Review, ReviewFoodMention
from app.models.stall import FoodItem, Stall
from app.services.geo import make_point
from app.utils.hashing import hash_device_identifier


def get_or_create_device_session(db: Session, raw_device_id: str) -> DeviceSession:
    device_hash = hash_device_identifier(raw_device_id)
    device = db.scalar(select(DeviceSession).where(DeviceSession.device_hash == device_hash))
    if device:
        device.last_seen_at = datetime.now(UTC)
        return device
    device = DeviceSession(device_hash=device_hash, last_seen_at=datetime.now(UTC))
    db.add(device)
    db.flush()
    return device


def ensure_review_allowed(db: Session, stall: Stall, device: DeviceSession, latitude: float, longitude: float) -> None:
    if device.blocked_until and device.blocked_until > datetime.now(UTC):
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Device is temporarily blocked")

    is_near = db.scalar(
        select(
            func.ST_DWithin(
                stall.location,
                make_point(latitude, longitude),
                settings.review_distance_meters,
            )
        )
    )
    if not is_near:
        device.trust_score = max(0.1, device.trust_score - 0.1)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Review allowed only within 50 meters of the stall",
        )

    already_reviewed = db.scalar(
        select(Review.id).where(
            Review.stall_id == stall.id,
            Review.device_session_id == device.id,
            Review.review_date == date.today(),
        )
    )
    if already_reviewed:
        device.trust_score = max(0.1, device.trust_score - 0.05)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Only one review per device per stall per day is allowed",
        )


def update_stall_aggregates(db: Session, stall: Stall) -> None:
    avg_rating, review_count, hygiene_score = db.execute(
        select(
            func.coalesce(func.avg(Review.rating), 0),
            func.count(Review.id),
            func.coalesce(func.avg(Review.hygiene_vote), 0),
        ).where(Review.stall_id == stall.id)
    ).one()
    stall.average_rating = round(float(avg_rating), 2)
    stall.review_count = int(review_count)
    stall.hygiene_score = round(float(hygiene_score), 2)


def upsert_food_mention(db: Session, stall: Stall, review: Review, mentioned_food_item: str | None) -> None:
    if not mentioned_food_item:
        return
    normalized = mentioned_food_item.strip()
    if not normalized:
        return
    food_item = db.scalar(
        select(FoodItem).where(FoodItem.stall_id == stall.id, func.lower(FoodItem.name) == normalized.lower())
    )
    if not food_item:
        food_item = FoodItem(stall_id=stall.id, name=normalized, source="review", mention_count=0)
        db.add(food_item)
        db.flush()
    food_item.mention_count += 1
    db.add(ReviewFoodMention(review_id=review.id, food_item_id=food_item.id, mentioned_name=normalized))


def update_crowd_stats(db: Session, stall_id) -> None:
    bucket = datetime.now(UTC).replace(minute=0, second=0, microsecond=0)
    crowd_stat = db.scalar(
        select(CrowdStat).where(CrowdStat.stall_id == stall_id, CrowdStat.hour_bucket == bucket)
    )
    if not crowd_stat:
        crowd_stat = CrowdStat(stall_id=stall_id, hour_bucket=bucket, review_count=0, crowd_level="low")
        db.add(crowd_stat)
    crowd_stat.review_count += 1
    if crowd_stat.review_count <= 2:
        crowd_stat.crowd_level = "low"
    elif crowd_stat.review_count <= 5:
        crowd_stat.crowd_level = "busy"
    else:
        crowd_stat.crowd_level = "peak"

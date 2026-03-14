import uuid
from datetime import date

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.rate_limiter import limiter
from app.db.session import get_db
from app.models.review import Review
from app.models.stall import Stall
from app.schemas.review import ReviewCreate, ReviewListResponse, ReviewRead
from app.services.geo import make_point
from app.services.reviews import (
    ensure_review_allowed,
    get_or_create_device_session,
    update_crowd_stats,
    update_stall_aggregates,
    upsert_food_mention,
)
from app.utils.pagination import paginate

router = APIRouter(tags=["reviews"])


@router.post("/reviews", response_model=ReviewRead, status_code=status.HTTP_201_CREATED)
@limiter.limit("30/minute")
def create_review(
    request: Request,
    payload: ReviewCreate,
    db: Session = Depends(get_db),
    x_device_id: str | None = Header(default=None, alias="X-Device-Id"),
) -> Review:
    if not x_device_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="X-Device-Id header is required")
    stall = db.scalar(select(Stall).where(Stall.id == payload.stall_id))
    if not stall:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stall not found")
    device = get_or_create_device_session(db, x_device_id)
    ensure_review_allowed(db, stall, device, payload.latitude, payload.longitude)

    review = Review(
        stall_id=stall.id,
        device_session_id=device.id,
        rating=payload.rating,
        text_review=payload.text_review,
        mentioned_food_item=payload.mentioned_food_item,
        latitude=payload.latitude,
        longitude=payload.longitude,
        review_location=make_point(payload.latitude, payload.longitude),
        review_date=date.today(),
        visit_verified=True,
        hygiene_vote=payload.hygiene_vote,
        trust_score_snapshot=device.trust_score,
    )
    db.add(review)
    db.flush()

    upsert_food_mention(db, stall, review, payload.mentioned_food_item)
    update_stall_aggregates(db, stall)
    update_crowd_stats(db, stall.id)
    device.review_count += 1
    db.commit()
    db.refresh(review)
    return review


@router.get("/stalls/{stall_id}/reviews", response_model=ReviewListResponse)
def get_stall_reviews(
    stall_id: uuid.UUID,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> ReviewListResponse:
    stall = db.scalar(select(Stall.id).where(Stall.id == stall_id))
    if not stall:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stall not found")
    query = (
        select(Review)
        .options(selectinload(Review.photos))
        .where(Review.stall_id == stall_id)
        .order_by(Review.created_at.desc())
    )
    page_data = paginate(db, query, page=page, page_size=page_size)
    return ReviewListResponse(
        items=[ReviewRead.model_validate(item) for item in page_data.items],
        total=page_data.total,
        page=page_data.page,
        page_size=page_data.page_size,
    )

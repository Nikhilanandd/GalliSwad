import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.db.session import get_db
from app.models.trail import FoodTrail, TrailStall
from app.schemas.stall import StallSummaryRead
from app.schemas.trail import TrailDetailRead, TrailRead, TrailStallRead

router = APIRouter(prefix="/trails", tags=["trails"])


@router.get("", response_model=list[TrailRead])
def list_trails(city: str | None = Query(default=None), db: Session = Depends(get_db)) -> list[FoodTrail]:
    query = select(FoodTrail).where(FoodTrail.is_published.is_(True)).order_by(FoodTrail.title.asc())
    if city:
        query = query.where(FoodTrail.city.ilike(f"%{city}%"))
    return db.scalars(query).all()


@router.get("/{trail_id}", response_model=TrailDetailRead)
def get_trail(trail_id: uuid.UUID, db: Session = Depends(get_db)) -> TrailDetailRead:
    trail = db.scalar(
        select(FoodTrail)
        .options(selectinload(FoodTrail.stalls).selectinload(TrailStall.stall))
        .where(FoodTrail.id == trail_id)
    )
    if not trail:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trail not found")
    return TrailDetailRead(
        id=trail.id,
        title=trail.title,
        city=trail.city,
        description=trail.description,
        is_published=trail.is_published,
        stalls=[
            TrailStallRead(stop_order=link.stop_order, stall=StallSummaryRead.model_validate(link.stall))
            for link in sorted(trail.stalls, key=lambda item: item.stop_order)
        ],
    )

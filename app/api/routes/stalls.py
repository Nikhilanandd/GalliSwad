import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import Float, cast, func, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_vendor
from app.core.config import settings
from app.core.rate_limiter import limiter
from app.db.session import get_db
from app.models.stall import FoodItem, Stall, StallPhoto
from app.models.suggestion import StallSuggestion
from app.models.vendor import Vendor
from app.schemas.stall import (
    NearbyStallRead,
    PopularFoodRead,
    StallCreate,
    StallRead,
    StallSuggestionCreate,
)
from app.services.cache import get_json, set_json
from app.services.geo import make_point
from app.services.qr_code import generate_stall_qr_code

router = APIRouter(prefix="/stalls", tags=["stalls"])


def serialize_stall(stall: Stall, crowd_level: str = "low") -> StallRead:
    popular_dishes = [item.name for item in sorted(stall.food_items, key=lambda item: item.mention_count, reverse=True)[:5]]
    return StallRead(
        id=stall.id,
        vendor_id=stall.vendor_id,
        stall_name=stall.stall_name,
        city=stall.city,
        description=stall.description,
        famous_food_items=stall.famous_food_items,
        price_range=stall.price_range,
        opening_hours=stall.opening_hours,
        latitude=stall.latitude,
        longitude=stall.longitude,
        food_category=stall.food_category,
        qr_code_url=stall.qr_code_url,
        average_rating=stall.average_rating,
        review_count=stall.review_count,
        hygiene_score=stall.hygiene_score,
        is_active=stall.is_active,
        photos=list(stall.photos),
        popular_dishes=popular_dishes,
        crowd_level=crowd_level,
        created_at=stall.created_at,
        updated_at=stall.updated_at,
    )


@router.post("", response_model=StallRead, status_code=status.HTTP_201_CREATED)
def create_stall(
    payload: StallCreate,
    db: Session = Depends(get_db),
    current_vendor: Vendor = Depends(get_current_vendor),
) -> StallRead:
    stall = Stall(
        vendor_id=current_vendor.id,
        stall_name=payload.stall_name,
        city=payload.city,
        description=payload.description,
        famous_food_items=payload.famous_food_items,
        price_range=payload.price_range,
        opening_hours=payload.opening_hours,
        latitude=payload.latitude,
        longitude=payload.longitude,
        location=make_point(payload.latitude, payload.longitude),
        food_category=payload.food_category,
    )
    db.add(stall)
    db.flush()

    stall.qr_code_url = generate_stall_qr_code(str(stall.id))

    for item_name in payload.famous_food_items:
        normalized = item_name.strip()
        if normalized:
            db.add(FoodItem(stall_id=stall.id, name=normalized, source="vendor", mention_count=1))

    for photo_url in payload.photo_urls:
        db.add(
            StallPhoto(
                stall_id=stall.id,
                file_path=photo_url,
                content_type="image/jpeg",
                width=None,
                height=None,
                size_bytes=0,
                is_primary=False,
            )
        )

    db.commit()
    db.refresh(stall)
    stall = db.scalar(
        select(Stall)
        .options(selectinload(Stall.photos), selectinload(Stall.food_items))
        .where(Stall.id == stall.id)
    )
    return serialize_stall(stall)


@router.get("/nearby", response_model=list[NearbyStallRead])
@limiter.limit("120/minute")
def get_nearby_stalls(
    request: Request,
    latitude: float = Query(...),
    longitude: float = Query(...),
    radius: int = Query(2000, ge=50, le=10000),
    city: str | None = Query(default=None),
    food_category: str | None = Query(default=None),
    min_rating: float | None = Query(default=None, ge=0, le=5),
    price_range: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[NearbyStallRead]:
    cache_key = f"nearby:{round(latitude, 4)}:{round(longitude, 4)}:{radius}:{city}:{food_category}:{min_rating}:{price_range}"
    cached = get_json(cache_key)
    if cached:
        return [NearbyStallRead(**item) for item in cached]

    distance_expr = func.ST_Distance(Stall.location, make_point(latitude, longitude)).label("distance_meters")
    query = select(Stall, distance_expr).where(func.ST_DWithin(Stall.location, make_point(latitude, longitude), radius))
    if city:
        query = query.where(Stall.city.ilike(f"%{city}%"))
    if food_category:
        query = query.where(Stall.food_category.ilike(f"%{food_category}%"))
    if min_rating is not None:
        query = query.where(Stall.average_rating >= min_rating)
    if price_range:
        query = query.where(Stall.price_range == price_range)

    rows = db.execute(query.order_by(distance_expr.asc()).limit(50)).all()
    payload = [
        NearbyStallRead(
            id=stall.id,
            stall_name=stall.stall_name,
            city=stall.city,
            food_category=stall.food_category,
            price_range=stall.price_range,
            average_rating=stall.average_rating,
            review_count=stall.review_count,
            distance_meters=round(float(distance), 2),
        )
        for stall, distance in rows
    ]
    set_json(
        cache_key,
        [item.model_dump(mode="json") for item in payload],
        settings.nearby_cache_ttl_seconds,
    )
    return payload


@router.get("/search", response_model=list[NearbyStallRead])
def search_stalls(
    query_text: str | None = Query(default=None),
    city: str | None = Query(default=None),
    food_category: str | None = Query(default=None),
    min_rating: float | None = Query(default=None, ge=0, le=5),
    max_distance: int | None = Query(default=None, ge=50, le=10000),
    price_range: str | None = Query(default=None),
    latitude: float | None = Query(default=None),
    longitude: float | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[NearbyStallRead]:
    if max_distance and (latitude is None or longitude is None):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Latitude and longitude required for distance filtering")

    distance_expr = (
        func.ST_Distance(Stall.location, make_point(latitude, longitude)).label("distance_meters")
        if latitude is not None and longitude is not None
        else cast(0, Float).label("distance_meters")
    )
    query = select(Stall, distance_expr)
    if query_text:
        pattern = f"%{query_text}%"
        query = query.where(
            Stall.stall_name.ilike(pattern)
            | Stall.description.ilike(pattern)
            | Stall.food_category.ilike(pattern)
        )
    if city:
        query = query.where(Stall.city.ilike(f"%{city}%"))
    if food_category:
        query = query.where(Stall.food_category.ilike(f"%{food_category}%"))
    if min_rating is not None:
        query = query.where(Stall.average_rating >= min_rating)
    if price_range:
        query = query.where(Stall.price_range == price_range)
    if max_distance and latitude is not None and longitude is not None:
        query = query.where(func.ST_DWithin(Stall.location, make_point(latitude, longitude), max_distance))

    rows = db.execute(query.order_by(Stall.average_rating.desc(), Stall.review_count.desc()).limit(50)).all()
    return [
        NearbyStallRead(
            id=stall.id,
            stall_name=stall.stall_name,
            city=stall.city,
            food_category=stall.food_category,
            price_range=stall.price_range,
            average_rating=stall.average_rating,
            review_count=stall.review_count,
            distance_meters=round(float(distance), 2),
        )
        for stall, distance in rows
    ]


@router.post("/suggestions", status_code=status.HTTP_201_CREATED)
def create_stall_suggestion(payload: StallSuggestionCreate, db: Session = Depends(get_db)) -> dict:
    suggestion = StallSuggestion(
        stall_name=payload.stall_name,
        vendor_name=payload.vendor_name,
        city=payload.city,
        description=payload.description,
        famous_food_items=payload.famous_food_items,
        price_range=payload.price_range,
        opening_hours=payload.opening_hours,
        latitude=payload.latitude,
        longitude=payload.longitude,
        location=make_point(payload.latitude, payload.longitude),
        food_category=payload.food_category,
        status="pending",
    )
    db.add(suggestion)
    db.commit()
    return {"id": str(suggestion.id), "status": suggestion.status}


@router.get("/{stall_id}/popular-foods", response_model=list[PopularFoodRead])
def get_popular_foods(stall_id: uuid.UUID, db: Session = Depends(get_db)) -> list[PopularFoodRead]:
    foods = db.scalars(
        select(FoodItem)
        .where(FoodItem.stall_id == stall_id)
        .order_by(FoodItem.mention_count.desc(), FoodItem.name.asc())
        .limit(10)
    ).all()
    return [PopularFoodRead(name=food.name, mention_count=food.mention_count) for food in foods]


@router.get("/{stall_id}", response_model=StallRead)
def get_stall(stall_id: uuid.UUID, db: Session = Depends(get_db)) -> StallRead:
    stall = db.scalar(
        select(Stall)
        .options(selectinload(Stall.photos), selectinload(Stall.food_items), selectinload(Stall.crowd_stats))
        .where(Stall.id == stall_id)
    )
    if not stall:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stall not found")
    latest_crowd = max(stall.crowd_stats, key=lambda item: item.hour_bucket) if stall.crowd_stats else None
    crowd_level = latest_crowd.crowd_level if latest_crowd else "low"
    return serialize_stall(stall, crowd_level=crowd_level)

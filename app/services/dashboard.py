from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.review import CrowdStat, Review
from app.models.stall import FoodItem, Stall


def build_vendor_dashboard(db: Session, vendor_id) -> dict:
    stalls = db.scalars(select(Stall).where(Stall.vendor_id == vendor_id)).all()
    stall_ids = [stall.id for stall in stalls]
    if not stall_ids:
        return {
            "stall_count": 0,
            "review_count": 0,
            "average_rating": 0,
            "popular_dishes": [],
            "busy_now_count": 0,
        }

    review_count = db.scalar(select(func.count(Review.id)).where(Review.stall_id.in_(stall_ids))) or 0
    average_rating = (
        db.scalar(select(func.coalesce(func.avg(Review.rating), 0)).where(Review.stall_id.in_(stall_ids))) or 0
    )
    popular_dishes = db.execute(
        select(FoodItem.name, func.sum(FoodItem.mention_count).label("mentions"))
        .where(FoodItem.stall_id.in_(stall_ids))
        .group_by(FoodItem.name)
        .order_by(func.sum(FoodItem.mention_count).desc(), FoodItem.name.asc())
        .limit(5)
    ).all()
    busy_now_count = db.scalar(
        select(func.count(CrowdStat.id)).where(
            CrowdStat.stall_id.in_(stall_ids),
            CrowdStat.crowd_level.in_(["busy", "peak"]),
        )
    ) or 0
    return {
        "stall_count": len(stalls),
        "review_count": review_count,
        "average_rating": round(float(average_rating), 2),
        "popular_dishes": [name for name, _ in popular_dishes],
        "busy_now_count": busy_now_count,
    }

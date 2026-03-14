from datetime import UTC, date, datetime

from sqlalchemy import select

from app.core.security import get_password_hash
from app.db.session import SessionLocal
from app.models.review import DeviceSession, Review
from app.models.stall import FoodItem, Stall
from app.models.trail import FoodTrail, TrailStall
from app.models.vendor import Vendor
from app.services.geo import make_point
from app.services.qr_code import generate_stall_qr_code
from app.services.reviews import update_crowd_stats, update_stall_aggregates
from app.utils.hashing import hash_device_identifier


def seed() -> None:
    db = SessionLocal()
    try:
        existing_vendor = db.scalar(select(Vendor).where(Vendor.phone_number == "+919900000001"))
        if existing_vendor:
            return

        vendor = Vendor(
            vendor_name="Raju Chaat Wale",
            phone_number="+919900000001",
            city="Hyderabad",
            password_hash=get_password_hash("changeme123"),
        )
        db.add(vendor)
        db.flush()

        stall_one = Stall(
            vendor_id=vendor.id,
            stall_name="Raju Chaat Corner",
            city="Hyderabad",
            description="Late evening chaat stall near Charminar with pani puri, dahi puri and masala soda.",
            famous_food_items=["Pani Puri", "Dahi Puri", "Masala Soda"],
            price_range="budget",
            opening_hours="5:00 PM - 11:30 PM",
            latitude=17.3616,
            longitude=78.4747,
            location=make_point(17.3616, 78.4747),
            food_category="chaat",
        )
        stall_two = Stall(
            vendor_id=vendor.id,
            stall_name="Naseer Haleem Point",
            city="Hyderabad",
            description="Seasonal haleem and kebab cart popular with night-time crowds.",
            famous_food_items=["Haleem", "Seekh Kebab"],
            price_range="affordable",
            opening_hours="6:00 PM - 1:00 AM",
            latitude=17.3850,
            longitude=78.4867,
            location=make_point(17.3850, 78.4867),
            food_category="kebab",
        )
        db.add_all([stall_one, stall_two])
        db.flush()

        stall_one.qr_code_url = generate_stall_qr_code(str(stall_one.id))
        stall_two.qr_code_url = generate_stall_qr_code(str(stall_two.id))

        for name in stall_one.famous_food_items:
            db.add(FoodItem(stall_id=stall_one.id, name=name, source="vendor", mention_count=1))
        for name in stall_two.famous_food_items:
            db.add(FoodItem(stall_id=stall_two.id, name=name, source="vendor", mention_count=1))

        device = DeviceSession(
            device_hash=hash_device_identifier("sample-device-1"),
            trust_score=1.0,
            review_count=0,
            last_seen_at=datetime.now(UTC),
        )
        db.add(device)
        db.flush()

        review = Review(
            stall_id=stall_one.id,
            device_session_id=device.id,
            rating=5,
            text_review="Very crisp puris and properly spicy pani.",
            mentioned_food_item="Pani Puri",
            latitude=17.3617,
            longitude=78.4748,
            review_location=make_point(17.3617, 78.4748),
            review_date=date.today(),
            visit_verified=True,
            hygiene_vote=4,
            trust_score_snapshot=1.0,
        )
        db.add(review)
        db.flush()
        device.review_count += 1
        update_stall_aggregates(db, stall_one)
        update_crowd_stats(db, stall_one.id)

        trail = FoodTrail(
            title="Hyderabad Night Food Trail",
            city="Hyderabad",
            description="A short trail covering iconic late-evening street food around the old city.",
            is_published=True,
        )
        db.add(trail)
        db.flush()
        db.add_all(
            [
                TrailStall(trail_id=trail.id, stall_id=stall_one.id, stop_order=1),
                TrailStall(trail_id=trail.id, stall_id=stall_two.id, stop_order=2),
            ]
        )

        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed()

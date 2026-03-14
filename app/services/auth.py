from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import verify_password
from app.models.vendor import Vendor


def authenticate_vendor(db: Session, phone_number: str, password: str) -> Vendor | None:
    vendor = db.scalar(select(Vendor).where(Vendor.phone_number == phone_number))
    if not vendor or not verify_password(password, vendor.password_hash):
        return None
    return vendor

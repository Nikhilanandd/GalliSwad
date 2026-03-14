from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.rate_limiter import limiter
from app.core.security import create_access_token, get_password_hash
from app.db.session import get_db
from app.models.vendor import Vendor
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.schemas.vendor import VendorRead
from app.services.auth import authenticate_vendor

router = APIRouter(prefix="/auth", tags=["auth"])


def create_vendor_account(db: Session, payload: RegisterRequest) -> Vendor:
    existing = db.scalar(select(Vendor).where(Vendor.phone_number == payload.phone_number))
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Phone number already registered")
    vendor = Vendor(
        vendor_name=payload.vendor_name,
        phone_number=payload.phone_number,
        city=payload.city,
        password_hash=get_password_hash(payload.password),
    )
    db.add(vendor)
    db.commit()
    db.refresh(vendor)
    return vendor


@router.post("/register", response_model=VendorRead, status_code=status.HTTP_201_CREATED)
@limiter.limit("10/minute")
def register_vendor(request: Request, payload: RegisterRequest, db: Session = Depends(get_db)) -> Vendor:
    return create_vendor_account(db, payload)


@router.post("/login", response_model=TokenResponse)
@limiter.limit("20/minute")
def login_vendor(request: Request, payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    vendor = authenticate_vendor(db, payload.phone_number, payload.password)
    if not vendor:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid phone number or password")
    token = create_access_token(str(vendor.id))
    return TokenResponse(access_token=token)

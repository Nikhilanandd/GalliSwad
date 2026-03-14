import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_vendor
from app.api.routes.auth import create_vendor_account
from app.core.rate_limiter import limiter
from app.db.session import get_db
from app.models.vendor import Vendor
from app.schemas.auth import RegisterRequest
from app.schemas.vendor import VendorDashboardRead, VendorRead
from app.services.dashboard import build_vendor_dashboard

router = APIRouter(prefix="/vendors", tags=["vendors"])


@router.post("/register", response_model=VendorRead, status_code=status.HTTP_201_CREATED)
@limiter.limit("10/minute")
def vendor_register_alias(request: Request, payload: RegisterRequest, db: Session = Depends(get_db)) -> Vendor:
    return create_vendor_account(db, payload)


@router.get("/me/dashboard", response_model=VendorDashboardRead)
def get_vendor_dashboard(
    current_vendor: Vendor = Depends(get_current_vendor), db: Session = Depends(get_db)
) -> VendorDashboardRead:
    return VendorDashboardRead(**build_vendor_dashboard(db, current_vendor.id))


@router.get("/{vendor_id}", response_model=VendorRead)
def get_vendor(vendor_id: uuid.UUID, db: Session = Depends(get_db)) -> Vendor:
    vendor = db.scalar(select(Vendor).where(Vendor.id == vendor_id))
    if not vendor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vendor not found")
    return vendor

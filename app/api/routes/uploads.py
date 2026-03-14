import uuid

from fastapi import APIRouter, Depends, File, Header, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_vendor
from app.db.session import get_db
from app.models.review import Review, ReviewPhoto
from app.models.stall import Stall, StallPhoto
from app.models.vendor import Vendor
from app.schemas.upload import UploadResponse
from app.services.reviews import get_or_create_device_session
from app.services.storage import store_upload

router = APIRouter(prefix="/uploads", tags=["uploads"])


@router.post("/stalls/{stall_id}", response_model=list[UploadResponse], status_code=status.HTTP_201_CREATED)
async def upload_stall_photos(
    stall_id: uuid.UUID,
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db),
    current_vendor: Vendor = Depends(get_current_vendor),
) -> list[UploadResponse]:
    stall = db.scalar(select(Stall).where(Stall.id == stall_id, Stall.vendor_id == current_vendor.id))
    if not stall:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stall not found")
    uploaded = []
    for upload in files:
        metadata = await store_upload(upload, f"stalls/{stall_id}")
        photo = StallPhoto(stall_id=stall_id, **metadata)
        db.add(photo)
        db.flush()
        uploaded.append(UploadResponse.model_validate(photo))
    db.commit()
    return uploaded


@router.post("/reviews/{review_id}", response_model=list[UploadResponse], status_code=status.HTTP_201_CREATED)
async def upload_review_photos(
    review_id: uuid.UUID,
    files: list[UploadFile] = File(...),
    x_device_id: str | None = Header(default=None, alias="X-Device-Id"),
    db: Session = Depends(get_db),
) -> list[UploadResponse]:
    if not x_device_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="X-Device-Id header is required")
    review = db.scalar(select(Review).where(Review.id == review_id))
    if not review:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
    device = get_or_create_device_session(db, x_device_id)
    if review.device_session_id != device.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Photo upload not allowed for this review")
    uploaded = []
    for upload in files:
        metadata = await store_upload(upload, f"reviews/{review_id}")
        photo = ReviewPhoto(review_id=review_id, **metadata)
        db.add(photo)
        db.flush()
        uploaded.append(UploadResponse.model_validate(photo))
    db.commit()
    return uploaded

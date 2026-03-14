from fastapi import APIRouter

from app.api.routes import auth, reviews, stalls, trails, uploads, vendors

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(vendors.router)
api_router.include_router(stalls.router)
api_router.include_router(reviews.router)
api_router.include_router(trails.router)
api_router.include_router(uploads.router)

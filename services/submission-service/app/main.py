from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.config import settings
from app.limiter import limiter
from app.routers import admin, submissions

app = FastAPI(
    title="Photo Platform — Submission Service",
    description="Photo upload, metadata storage, classification, and admin queries.",
    version="1.0.0",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(submissions.router)
app.include_router(admin.router)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "service": "submission-service"}


@app.get("/api/v1/safety/config")
async def safety_config() -> dict:
    """Public documentation of active safety limits."""
    return {
        "rate_limit": settings.safety_rate_limit,
        "max_photo_bytes": settings.safety_max_photo_bytes,
        "allowed_mime_types": list(settings.allowed_mime_set),
        "max_submissions_per_day": settings.safety_max_submissions_per_day,
        "min_age": settings.safety_min_age,
        "max_age": settings.safety_max_age,
        "max_description_length": settings.safety_max_description_length,
    }

"""Configurable safety checks for submissions."""

from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, UploadFile
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import Submission

GENDER_OPTIONS = {"male", "female", "non-binary", "other", "prefer_not_to_say"}


def validate_metadata(
    name: str,
    age: int,
    place_of_living: str,
    gender: str,
    country_of_origin: str,
    description: str | None,
) -> None:
    if not name.strip() or len(name) > 255:
        raise HTTPException(status_code=400, detail="Invalid name")
    if age < settings.safety_min_age or age > settings.safety_max_age:
        raise HTTPException(
            status_code=400,
            detail=f"Age must be between {settings.safety_min_age} and {settings.safety_max_age}",
        )
    if not place_of_living.strip() or len(place_of_living) > 255:
        raise HTTPException(status_code=400, detail="Invalid place of living")
    if gender.lower() not in GENDER_OPTIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Gender must be one of: {', '.join(sorted(GENDER_OPTIONS))}",
        )
    if not country_of_origin.strip() or len(country_of_origin) > 128:
        raise HTTPException(status_code=400, detail="Invalid country of origin")
    if description and len(description) > settings.safety_max_description_length:
        raise HTTPException(
            status_code=400,
            detail=f"Description exceeds {settings.safety_max_description_length} characters",
        )


async def validate_photo(file: UploadFile, data: bytes) -> None:
    if len(data) > settings.safety_max_photo_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"Photo exceeds max size of {settings.safety_max_photo_bytes} bytes",
        )
    content_type = file.content_type or ""
    if content_type not in settings.allowed_mime_set:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported media type. Allowed: {settings.safety_allowed_mime_types}",
        )


async def check_daily_submission_limit(db: AsyncSession, user_id: int) -> None:
    since = datetime.now(timezone.utc) - timedelta(days=1)
    count_stmt = (
        select(func.count())
        .select_from(Submission)
        .where(Submission.user_id == user_id, Submission.created_at >= since)
    )
    result = await db.execute(count_stmt)
    count = result.scalar() or 0
    if count >= settings.safety_max_submissions_per_day:
        raise HTTPException(
            status_code=429,
            detail=f"Daily submission limit ({settings.safety_max_submissions_per_day}) reached",
        )

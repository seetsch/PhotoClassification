from fastapi import APIRouter, Depends, File, Form, Request, UploadFile, status

from app.config import settings
from app.limiter import limiter
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.classifier import classify_photo
from app.database import get_db
from app.dependencies import get_current_user
from app.models import Submission
from app.safety import (
    check_daily_submission_limit,
    validate_metadata,
    validate_photo,
)
from app.schemas import SubmissionResponse
from app.security import AuthContext
from app.storage import upload_photo

router = APIRouter(prefix="/api/v1/submissions", tags=["submissions"])


@router.post("", response_model=SubmissionResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit(settings.safety_rate_limit)
async def create_submission(
    request: Request,
    name: str = Form(...),
    age: int = Form(...),
    place_of_living: str = Form(...),
    gender: str = Form(...),
    country_of_origin: str = Form(...),
    description: str | None = Form(None),
    photo: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    user: AuthContext = Depends(get_current_user),
) -> Submission:
    validate_metadata(name, age, place_of_living, gender, country_of_origin, description)
    await check_daily_submission_limit(db, user.user_id)

    data = await photo.read()
    await validate_photo(photo, data)

    classification = classify_photo(data)
    photo_key, photo_url = upload_photo(data, photo.content_type or "image/jpeg", user.user_id)

    submission = Submission(
        user_id=user.user_id,
        user_email=user.email,
        name=name.strip(),
        age=age,
        place_of_living=place_of_living.strip(),
        gender=gender.lower(),
        country_of_origin=country_of_origin.strip(),
        description=description.strip() if description else None,
        photo_key=photo_key,
        photo_url=photo_url,
        classification_label=classification["label"],
        classification_confidence=classification["confidence"],
        classification_details=classification.get("details"),
    )
    db.add(submission)
    await db.commit()
    await db.refresh(submission)
    return submission


@router.get("/me", response_model=list[SubmissionResponse])
async def my_submissions(
    db: AsyncSession = Depends(get_db),
    user: AuthContext = Depends(get_current_user),
) -> list[Submission]:
    result = await db.execute(
        select(Submission)
        .where(Submission.user_id == user.user_id)
        .order_by(Submission.created_at.desc())
    )
    return list(result.scalars().all())

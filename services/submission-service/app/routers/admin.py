from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_admin
from app.models import Submission
from app.schemas import SubmissionListResponse, SubmissionResponse
from app.security import AuthContext

router = APIRouter(prefix="/api/v1/admin", tags=["admin"])


@router.get("/submissions", response_model=SubmissionListResponse)
async def list_submissions(
    age_min: int | None = Query(None, ge=0),
    age_max: int | None = Query(None, ge=0),
    gender: str | None = Query(None),
    place_of_living: str | None = Query(None),
    country_of_origin: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    _admin: AuthContext = Depends(require_admin),
) -> SubmissionListResponse:
    query = select(Submission)
    count_query = select(func.count()).select_from(Submission)

    if age_min is not None:
        query = query.where(Submission.age >= age_min)
        count_query = count_query.where(Submission.age >= age_min)
    if age_max is not None:
        query = query.where(Submission.age <= age_max)
        count_query = count_query.where(Submission.age <= age_max)
    if gender:
        query = query.where(Submission.gender == gender.lower())
        count_query = count_query.where(Submission.gender == gender.lower())
    if place_of_living:
        pattern = f"%{place_of_living}%"
        query = query.where(Submission.place_of_living.ilike(pattern))
        count_query = count_query.where(Submission.place_of_living.ilike(pattern))
    if country_of_origin:
        pattern = f"%{country_of_origin}%"
        query = query.where(Submission.country_of_origin.ilike(pattern))
        count_query = count_query.where(Submission.country_of_origin.ilike(pattern))

    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    offset = (page - 1) * page_size
    query = query.order_by(Submission.created_at.desc()).offset(offset).limit(page_size)
    result = await db.execute(query)
    items = list(result.scalars().all())

    return SubmissionListResponse(
        items=[SubmissionResponse.model_validate(i) for i in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/submissions/{submission_id}", response_model=SubmissionResponse)
async def get_submission(
    submission_id: int,
    db: AsyncSession = Depends(get_db),
    _admin: AuthContext = Depends(require_admin),
) -> Submission:
    result = await db.execute(select(Submission).where(Submission.id == submission_id))
    submission = result.scalar_one_or_none()
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")
    return submission

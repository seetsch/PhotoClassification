from datetime import datetime

from pydantic import BaseModel, Field


class ClassificationResult(BaseModel):
    label: str
    confidence: float
    details: dict | None = None


class SubmissionResponse(BaseModel):
    id: int
    user_id: int
    user_email: str
    name: str
    age: int
    place_of_living: str
    gender: str
    country_of_origin: str
    description: str | None
    photo_key: str
    photo_url: str
    classification_label: str
    classification_confidence: float
    classification_details: dict | None
    created_at: datetime

    model_config = {"from_attributes": True}


class SubmissionListResponse(BaseModel):
    items: list[SubmissionResponse]
    total: int
    page: int
    page_size: int


class AdminFilterParams(BaseModel):
    age_min: int | None = Field(default=None, ge=0)
    age_max: int | None = Field(default=None, ge=0)
    gender: str | None = None
    place_of_living: str | None = None
    country_of_origin: str | None = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)

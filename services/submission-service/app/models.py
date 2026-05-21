from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSON
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Submission(Base):
    __tablename__ = "submissions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, index=True)
    user_email: Mapped[str] = mapped_column(String(255))
    name: Mapped[str] = mapped_column(String(255))
    age: Mapped[int] = mapped_column(Integer, index=True)
    place_of_living: Mapped[str] = mapped_column(String(255), index=True)
    gender: Mapped[str] = mapped_column(String(64), index=True)
    country_of_origin: Mapped[str] = mapped_column(String(128), index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    photo_key: Mapped[str] = mapped_column(String(512))
    photo_url: Mapped[str] = mapped_column(String(1024))
    classification_label: Mapped[str] = mapped_column(String(128))
    classification_confidence: Mapped[float] = mapped_column(Float)
    classification_details: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )

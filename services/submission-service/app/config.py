from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = Field(
        default="postgresql+asyncpg://submission:submission_secret@localhost:5432/submission_db",
        validation_alias="SUBMISSION_DATABASE_URL",
    )
    jwt_secret: str = Field(default="dev-secret-change-in-production", validation_alias="JWT_SECRET")
    jwt_algorithm: str = Field(default="HS256", validation_alias="JWT_ALGORITHM")
    cors_origins: str = Field(
        default="http://localhost:3000,http://localhost:5173",
        validation_alias="CORS_ORIGINS",
    )
    submission_service_port: int = Field(default=8002, validation_alias="SUBMISSION_SERVICE_PORT")
    auth_service_url: str = Field(
        default="http://localhost:8001", validation_alias="AUTH_SERVICE_URL"
    )

    minio_endpoint: str = Field(default="localhost:9000", validation_alias="MINIO_ENDPOINT")
    minio_access_key: str = Field(default="minioadmin", validation_alias="MINIO_ACCESS_KEY")
    minio_secret_key: str = Field(default="minioadmin", validation_alias="MINIO_SECRET_KEY")
    minio_bucket: str = Field(default="photos", validation_alias="MINIO_BUCKET")
    minio_secure: bool = Field(default=False, validation_alias="MINIO_SECURE")
    minio_public_url: str = Field(
        default="http://localhost:9000", validation_alias="MINIO_PUBLIC_URL"
    )

    safety_rate_limit: str = Field(default="10/minute", validation_alias="SAFETY_RATE_LIMIT")
    safety_max_photo_bytes: int = Field(
        default=5_242_880, validation_alias="SAFETY_MAX_PHOTO_BYTES"
    )
    safety_allowed_mime_types: str = Field(
        default="image/jpeg,image/png,image/webp",
        validation_alias="SAFETY_ALLOWED_MIME_TYPES",
    )
    safety_max_submissions_per_day: int = Field(
        default=5, validation_alias="SAFETY_MAX_SUBMISSIONS_PER_DAY"
    )
    safety_min_age: int = Field(default=13, validation_alias="SAFETY_MIN_AGE")
    safety_max_age: int = Field(default=120, validation_alias="SAFETY_MAX_AGE")
    safety_max_description_length: int = Field(
        default=2000, validation_alias="SAFETY_MAX_DESCRIPTION_LENGTH"
    )

    @property
    def allowed_mime_set(self) -> set[str]:
        return {m.strip() for m in self.safety_allowed_mime_types.split(",") if m.strip()}


settings = Settings()

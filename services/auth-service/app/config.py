from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = Field(
        default="postgresql+asyncpg://auth:auth_secret@localhost:5432/auth_db",
        validation_alias="AUTH_DATABASE_URL",
    )
    jwt_secret: str = "dev-secret-change-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    cors_origins: str = "http://localhost:3000,http://localhost:5173"
    auth_service_port: int = 8001
    admin_email: str = "admin@example.com"
    admin_password: str = "AdminChangeMe123!"


settings = Settings()

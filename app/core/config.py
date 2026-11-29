"""Application configuration using Pydantic Settings."""

from functools import lru_cache
from typing import Annotated

from pydantic import Field, PostgresDsn, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Application
    APP_NAME: str = "fastapi-starter"
    APP_ENV: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str = Field(
        default="dev-secret-key-change-in-production-min-32-chars!!", min_length=32
    )
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Database
    DATABASE_URL: PostgresDsn = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/fastapi_starter"
    )  # type: ignore[assignment]
    DATABASE_ECHO: bool = False

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # CORS
    BACKEND_CORS_ORIGINS: Annotated[
        list[str], Field(default_factory=lambda: ["http://localhost:3000", "http://localhost:8080"])
    ]  # type: ignore[misc]

    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_AUTH: str = "5/minute"  # Stricter for auth endpoints
    RATE_LIMIT_API: str = "100/minute"  # General API endpoints
    RATE_LIMIT_HEALTH: str = "60/minute"  # Health check

    # Email (optional)
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    EMAILS_FROM_EMAIL: str = ""
    EMAILS_FROM_NAME: str = ""

    @computed_field
    def database_url_sync(self) -> str:
        """Return synchronous database URL for Alembic."""
        return str(self.DATABASE_URL).replace("postgresql+asyncpg", "postgresql")


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()  # type: ignore[call-arg]


settings = get_settings()

from pydantic_settings import BaseSettings
from pydantic import EmailStr


class Settings(BaseSettings):
    PROJECT_NAME: str = "DocFlow AI"
    ENV: str = "development"

    # For local dev we default to sqlite; on Railway you'll set DATABASE_URL env
    DATABASE_URL: str = "sqlite+aiosqlite:///./docflow.db"
    REDIS_URL: str = "redis://localhost:6379/0"

    # JWT
    JWT_SECRET_KEY: str = "change-me-in-env"
    JWT_REFRESH_SECRET_KEY: str = "change-me-refresh-in-env"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    # External services (dummy defaults for local dev)
    GROQ_API_KEY: str = "dummy"
    R2_ENDPOINT_URL: str = "https://example.com"
    R2_ACCESS_KEY_ID: str = "dummy"
    R2_SECRET_ACCESS_KEY: str = "dummy"
    R2_BUCKET_NAME: str = "docflow-ai"

    RESEND_API_KEY: str = "dummy"
    RESEND_FROM_EMAIL: EmailStr = "no-reply@example.com"

    # Freemium limits
    ANONYMOUS_MAX_DOCS: int = 3
    FREE_TIER_MONTHLY_DOCS: int = 100

    class Config:
        env_file = ".env"


settings = Settings()

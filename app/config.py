from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@db:5432/ems"

    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # SSO Configuration
    SSO_ENABLED: bool = False
    SSO_CLIENT_ID_GOOGLE: Optional[str] = None
    SSO_CLIENT_SECRET_GOOGLE: Optional[str] = None
    SSO_REDIRECT_URI_GOOGLE: Optional[str] = None

    SSO_CLIENT_ID_OKTA: Optional[str] = None
    SSO_CLIENT_SECRET_OKTA: Optional[str] = None
    SSO_REDIRECT_URI_OKTA: Optional[str] = None
    SSO_OKTA_DOMAIN: Optional[str] = None

    # Application Settings
    ENVIRONMENT: str = "development"
    DEBUG: bool = False
    EVIDENCE_DIR: str = "/app/data/evidence"
    MAX_FILE_SIZE: int = 20971520  # 20MB in bytes
    MAX_FILES_PER_UPLOAD: int = 5
    ALLOWED_FILE_TYPES: str = "pdf,png,jpg,jpeg"

    # CORS Settings
    CORS_ORIGINS: str = "http://localhost:8000,http://localhost:3000"  # Comma-separated list

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True
    )

    @property
    def allowed_extensions(self) -> set:
        """Get allowed file extensions as a set."""
        return set(self.ALLOWED_FILE_TYPES.split(","))

    @property
    def cors_origins_list(self) -> list:
        """Get CORS origins as a list."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]


# Create global settings instance
settings = Settings()

from functools import lru_cache

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "DaurComm Intelligence Platform API"
    app_env: str = "development"
    database_url: str = (
        "postgresql+psycopg://daurcomm:daurcomm_local_only_change_me@"
        "localhost:5432/daurcomm"
    )
    cors_origins: str = "http://localhost:5173,http://localhost:8080"
    jwt_secret_key: str = "local-development-only-change-before-deployment"
    access_token_minutes: int = Field(default=30, ge=5, le=1440)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @model_validator(mode="after")
    def validate_production_secrets(self) -> "Settings":
        if self.app_env.lower() == "production":
            if self.jwt_secret_key == "local-development-only-change-before-deployment":
                raise ValueError("JWT_SECRET_KEY must be configured outside development.")
            if len(self.jwt_secret_key) < 32:
                raise ValueError("JWT_SECRET_KEY must contain at least 32 characters.")
        return self

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()

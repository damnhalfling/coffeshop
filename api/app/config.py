"""Application configuration using Pydantic BaseSettings.

Supports environment variable overrides for all settings.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment variable support.

    All settings can be overridden via environment variables.
    For example, JWT_SECRET_KEY can be set as an env var to override the default.
    """

    # JWT Configuration
    jwt_secret_key: str = "dev-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"

    # External Service URLs
    payment_url: str = "https://challenge.trio.dev/api/v1/payment"
    notification_url: str = "https://challenge.trio.dev/api/v1/notification"

    # HTTP Client Timeout Settings (seconds)
    connect_timeout: float = 5.0
    read_timeout: float = 10.0

    model_config = {
        "env_prefix": "",
        "case_sensitive": False,
    }


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()

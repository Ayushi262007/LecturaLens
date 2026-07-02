import os
from pydantic_settings import BaseSettings
from typing import Optional

class ProductionSettings(BaseSettings):
    """
    Module 1: Centralized production configuration.
    Why it exists: Separates secrets and environment-specific config from code.
    """
    # Auth
    JWT_SECRET_KEY: str = "CHANGE_ME_IN_PRODUCTION"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRY_MINUTES: int = 60

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    CACHE_TTL_SECONDS: int = 3600

    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60

    # Monitoring
    ENABLE_METRICS: bool = True
    LOG_LEVEL: str = "INFO"

    # Cloud Provider
    CLOUD_PROVIDER: str = "azure"  # azure | gcp | aws

    class Config:
        env_file = ".env"
        extra = "ignore"

prod_settings = ProductionSettings()

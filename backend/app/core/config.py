import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from typing import List

BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent

class Settings(BaseSettings):
    """
    Application configuration settings.
    Loads from environment variables or .env file.
    Why it exists: To provide centralized, type-safe configuration management.
    Responsibilities: Loading .env variables, defining storage paths and constants.
    How it connects: Injected into services, routers, and DB connectors.
    Future AI Modules: Will store model paths, API keys (OpenAI, Gemini), vector DB URLs.
    """
    PROJECT_NAME: str = "AI Video Understanding System"
    API_V1_STR: str = "/api/v1"
    
    # Storage Paths
    STORAGE_DIR: Path = BASE_DIR / "storage"
    UPLOAD_DIR: Path = STORAGE_DIR / "uploads"
    PROCESSED_DIR: Path = STORAGE_DIR / "processed"
    AUDIO_DIR: Path = PROCESSED_DIR / "audio"
    FRAMES_DIR: Path = PROCESSED_DIR / "frames"
    METADATA_DIR: Path = PROCESSED_DIR / "metadata"
    THUMBNAIL_DIR: Path = PROCESSED_DIR / "thumbnails"
    LOGS_DIR: Path = BASE_DIR / "logs"

    # Video Processing Configs
    SUPPORTED_VIDEO_FORMATS: List[str] = [".mp4", ".mkv", ".avi", ".mov"]
    MAX_UPLOAD_SIZE_MB: int = 500
    FFMPEG_PATH: str = "ffmpeg"
    FRAME_EXTRACTION_INTERVAL_SEC: int = 5
    THUMBNAIL_QUALITY: int = 85

    # Server Configs
    CORS_ORIGINS: List[str] = ["*"]
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=True, extra="ignore")

settings = Settings()

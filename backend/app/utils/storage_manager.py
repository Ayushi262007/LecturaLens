from pathlib import Path
import shutil
from backend.app.core.logger import logger

class StorageManager:
    """
    Utility service for managing the filesystem.
    Why it exists: Centralizes file cleanup and path manipulations to prevent logic duplication.
    Responsibilities: Cleanup failed uploads, delete processed directories, handle temporary files.
    How it connects: Used by the Pipeline Orchestrator and Upload API for error recovery.
    Future AI Modules: Will handle cleanup of large model tensor files and temporary datasets.
    """
    @staticmethod
    def cleanup_failed_upload(file_path: Path):
        if file_path.exists():
            try:
                file_path.unlink()
                logger.info(f"Cleaned up failed file: {file_path}")
            except Exception as e:
                logger.error(f"Failed to clean up file {file_path}: {e}")

    @staticmethod
    def cleanup_directory(dir_path: Path):
        if dir_path.exists() and dir_path.is_dir():
            try:
                shutil.rmtree(dir_path)
                logger.info(f"Cleaned up directory: {dir_path}")
            except Exception as e:
                logger.error(f"Failed to clean up directory {dir_path}: {e}")

import os
import mimetypes
from pathlib import Path
from typing import Dict, Any
import subprocess
import json

from backend.app.core.config import settings
from backend.app.core.exceptions import InvalidVideoFormatError, FileTooLargeError, VideoProcessingError
from backend.app.core.logger import logger

class VideoValidator:
    """
    Service responsible for validating uploaded video files.
    Why it exists: To ensure only valid, safe, and processable videos enter the pipeline.
    Responsibilities: Check file extension, MIME type, file size, corruption, and basic codec info via ffprobe.
    How it connects: Called by the Pipeline Orchestrator or Upload API.
    Future AI Modules: Will ensure the video is suitable for specific models (e.g., minimum resolution for OCR, duration limits for Whisper).
    """

    @staticmethod
    def validate_extension(filename: str) -> None:
        ext = Path(filename).suffix.lower()
        if ext not in settings.SUPPORTED_VIDEO_FORMATS:
            logger.warning(f"Invalid extension rejected: {ext}")
            raise InvalidVideoFormatError(f"Supported formats: {', '.join(settings.SUPPORTED_VIDEO_FORMATS)}")

    @staticmethod
    def validate_size(file_size: int) -> None:
        max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        if file_size > max_bytes:
            logger.warning(f"File too large: {file_size} bytes")
            raise FileTooLargeError(f"Maximum allowed size is {settings.MAX_UPLOAD_SIZE_MB}MB.")

    @staticmethod
    def validate_integrity_and_get_info(file_path: Path) -> Dict[str, Any]:
        """
        Uses ffprobe to check if the video is readable and extract basic info.
        Raises VideoProcessingError if the file is corrupted.
        """
        try:
            cmd = [
                "ffprobe",
                "-v", "error",
                "-select_streams", "v:0",
                "-show_entries", "stream=codec_name,width,height,avg_frame_rate,duration",
                "-show_entries", "format=duration,size",
                "-of", "json",
                str(file_path)
            ]
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            info = json.loads(result.stdout)
            
            if "streams" not in info or not info["streams"]:
                raise VideoProcessingError("No video stream found in the file.")
                
            return info
        except subprocess.CalledProcessError as e:
            logger.error(f"ffprobe failed for {file_path}: {e.stderr}")
            raise VideoProcessingError("Video file is corrupted or unreadable.")
        except Exception as e:
            logger.error(f"Unexpected error validating {file_path}: {str(e)}")
            raise VideoProcessingError("Failed to validate video integrity.")

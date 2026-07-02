import subprocess
from pathlib import Path
from backend.app.core.config import settings
from backend.app.core.logger import logger
from backend.app.core.exceptions import VideoProcessingError

class AudioExtractor:
    """
    Service responsible for extracting audio from video files.
    Why it exists: Downstream AI speech models (Whisper) require audio input, not video.
    Responsibilities: Use FFmpeg to strip video, convert to mono 16kHz WAV format.
    How it connects: Called by the Pipeline Orchestrator after validation and metadata extraction.
    Future AI Modules: Output is directly consumed by Whisper or other ASR (Automatic Speech Recognition) systems.
    """
    @staticmethod
    def extract_audio(video_path: Path, upload_id: str) -> Path:
        logger.info(f"Extracting audio for {video_path.name}")
        audio_filename = f"{upload_id}.wav"
        audio_path = settings.AUDIO_DIR / audio_filename
        
        try:
            cmd = [
                settings.FFMPEG_PATH,
                "-y",  # Overwrite output
                "-i", str(video_path),
                "-vn", # Disable video
                "-acodec", "pcm_s16le", # WAV format
                "-ar", "16000", # 16kHz for speech recognition (Whisper)
                "-ac", "1", # Mono channel
                str(audio_path)
            ]
            subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True, text=True)
            logger.debug(f"Audio extracted successfully: {audio_path}")
            return audio_path
        except subprocess.CalledProcessError as e:
            logger.error(f"FFmpeg audio extraction failed: {e.stderr}")
            raise VideoProcessingError("Failed to extract audio from video.")
        except Exception as e:
            logger.error(f"Unexpected error in audio extraction: {str(e)}")
            raise VideoProcessingError("Unexpected error during audio extraction.")

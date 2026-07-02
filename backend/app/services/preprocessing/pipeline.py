from pathlib import Path
import json

from backend.app.core.logger import logger
from backend.app.services.preprocessing.validator import VideoValidator
from backend.app.services.preprocessing.metadata import MetadataExtractor
from backend.app.services.preprocessing.audio_extractor import AudioExtractor
from backend.app.services.preprocessing.frame_extractor import FrameExtractor
from backend.app.services.preprocessing.thumbnail_generator import ThumbnailGenerator
from backend.app.utils.storage_manager import StorageManager

class VideoProcessingPipeline:
    """
    Orchestrates the entire video preprocessing workflow.
    Why it exists: To provide a single unified entry point for processing a video.
    Responsibilities: Execute validation, metadata extraction, audio extraction, frame extraction, and thumbnail generation sequentially.
    How it connects: Called asynchronously by the Upload API.
    Future AI Modules: Will be expanded to trigger AI inference pipelines (Whisper transcription, RAG embedding) after preprocessing is complete.
    """
    
    @classmethod
    def run(cls, video_path: Path, upload_id: str):
        logger.info(f"Starting pipeline for upload_id: {upload_id}")
        
        try:
            # 1. Validation & Basic Info
            logger.info("Step 1: Validation")
            ffprobe_info = VideoValidator.validate_integrity_and_get_info(video_path)
            
            # 2. Extract Metadata
            logger.info("Step 2: Metadata Extraction")
            metadata_file = MetadataExtractor.extract_and_save(video_path, ffprobe_info, upload_id)
            
            # 3. Extract Audio
            logger.info("Step 3: Audio Extraction")
            audio_path = AudioExtractor.extract_audio(video_path, upload_id)
            
            # 4. Extract Frames
            logger.info("Step 4: Frame Extraction")
            frames = FrameExtractor.extract_frames(video_path, upload_id)
            
            # 5. Generate Thumbnail
            logger.info("Step 5: Thumbnail Generation")
            thumbnail_path = ThumbnailGenerator.generate_thumbnail(video_path, upload_id)
            
            # 6. Update Metadata with processed file paths
            cls._update_metadata(metadata_file, audio_path, frames, thumbnail_path)
            
            logger.info(f"Pipeline completed successfully for {upload_id}")
            
        except Exception as e:
            logger.error(f"Pipeline failed for {upload_id}: {str(e)}", exc_info=True)
            # Future Improvement: Store failure state in a database or Redis
            raise
            
    @staticmethod
    def _update_metadata(metadata_file: Path, audio_path: Path, frames: list, thumbnail_path: Path):
        try:
            with open(metadata_file, "r") as f:
                data = json.load(f)
                
            # Store relative paths for better portability
            data["processed_assets"] = {
                "audio": str(audio_path.relative_to(audio_path.parents[2])),
                "thumbnail": str(thumbnail_path.relative_to(thumbnail_path.parents[2])),
                "frames_dir": str(frames[0].parent.relative_to(frames[0].parents[3])) if frames else None,
                "frame_count": len(frames)
            }
            
            with open(metadata_file, "w") as f:
                json.dump(data, f, indent=4)
                
            logger.debug(f"Metadata updated with processed assets for {data.get('upload_id')}")
        except Exception as e:
            logger.error(f"Failed to update metadata: {e}")

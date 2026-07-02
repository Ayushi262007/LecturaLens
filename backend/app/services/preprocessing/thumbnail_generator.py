import cv2
from pathlib import Path
from backend.app.core.config import settings
from backend.app.core.logger import logger
from backend.app.core.exceptions import VideoProcessingError

class ThumbnailGenerator:
    """
    Service responsible for generating a preview thumbnail for the video.
    Why it exists: Frontend needs a lightweight preview image for the UI.
    Responsibilities: Extract the middle frame, resize it, and save it compressed.
    How it connects: Called by the Pipeline Orchestrator.
    Future AI Modules: Can be used as a representative image for quick visual embeddings.
    """
    @staticmethod
    def generate_thumbnail(video_path: Path, upload_id: str) -> Path:
        logger.info(f"Generating thumbnail for {video_path.name}")
        
        thumbnail_name = f"{upload_id}_thumb.jpg"
        thumbnail_path = settings.THUMBNAIL_DIR / thumbnail_name
        
        try:
            cap = cv2.VideoCapture(str(video_path))
            if not cap.isOpened():
                raise VideoProcessingError(f"OpenCV could not open video: {video_path}")
                
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            middle_frame = max(0, total_frames // 2)
            
            cap.set(cv2.CAP_PROP_POS_FRAMES, middle_frame)
            ret, frame = cap.read()
            cap.release()
            
            if not ret:
                raise VideoProcessingError("Failed to read middle frame for thumbnail.")
                
            # Resize thumbnail for optimization (e.g., width=640)
            height, width = frame.shape[:2]
            target_width = 640
            if width > target_width:
                scale = target_width / width
                target_height = int(height * scale)
                frame = cv2.resize(frame, (target_width, target_height), interpolation=cv2.INTER_AREA)
                
            # Save with specified quality
            cv2.imwrite(str(thumbnail_path), frame, [int(cv2.IMWRITE_JPEG_QUALITY), settings.THUMBNAIL_QUALITY])
            
            logger.debug(f"Thumbnail saved to {thumbnail_path}")
            return thumbnail_path
            
        except Exception as e:
            logger.error(f"Error generating thumbnail: {str(e)}")
            raise VideoProcessingError("Failed to generate thumbnail.")

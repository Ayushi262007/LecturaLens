import cv2
from pathlib import Path
from typing import List
from backend.app.core.config import settings
from backend.app.core.logger import logger
from backend.app.core.exceptions import VideoProcessingError

class FrameExtractor:
    """
    Service responsible for extracting key frames from video.
    Why it exists: Vision models (like CLIP, Gemini) often perform better or require sparse frames rather than continuous video streams.
    Responsibilities: Extract frames at a configurable interval using OpenCV.
    How it connects: Called by the Pipeline Orchestrator.
    Future AI Modules: Output frames are used for visual Q&A, OCR, and scene detection.
    """
    @staticmethod
    def extract_frames(video_path: Path, upload_id: str) -> List[Path]:
        logger.info(f"Extracting frames for {video_path.name} at interval {settings.FRAME_EXTRACTION_INTERVAL_SEC}s")
        
        output_dir = settings.FRAMES_DIR / upload_id
        output_dir.mkdir(parents=True, exist_ok=True)
        
        extracted_frames = []
        try:
            cap = cv2.VideoCapture(str(video_path))
            if not cap.isOpened():
                raise VideoProcessingError(f"OpenCV could not open video: {video_path}")
            
            fps = cap.get(cv2.CAP_PROP_FPS)
            if fps <= 0:
                fps = 30 # Fallback
            
            frame_interval = int(fps * settings.FRAME_EXTRACTION_INTERVAL_SEC)
            frame_count = 0
            saved_count = 0
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                    
                if frame_count % frame_interval == 0:
                    saved_count += 1
                    frame_name = f"frame_{saved_count:05d}.jpg"
                    frame_path = output_dir / frame_name
                    cv2.imwrite(str(frame_path), frame)
                    extracted_frames.append(frame_path)
                    
                frame_count += 1
                
            cap.release()
            logger.debug(f"Extracted {saved_count} frames to {output_dir}")
            return extracted_frames
            
        except Exception as e:
            logger.error(f"Error during frame extraction: {str(e)}")
            raise VideoProcessingError("Failed to extract frames.")

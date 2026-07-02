from pathlib import Path
from typing import Dict, Any
import json
import datetime
from backend.app.core.logger import logger
from backend.app.core.config import settings

class MetadataExtractor:
    """
    Service responsible for extracting and saving comprehensive video metadata.
    Why it exists: Downstream AI tasks (like RAG and Summarization) need exact video parameters to function optimally.
    Responsibilities: Extract codec, resolution, fps, frames count, etc., and save to metadata.json.
    How it connects: Called after validation in the Pipeline Orchestrator.
    Future AI Modules: Will append generated transcripts, summaries, and detected objects to this metadata.
    """
    
    @staticmethod
    def extract_and_save(video_path: Path, ffprobe_info: Dict[str, Any], upload_id: str) -> Path:
        """
        Extracts metadata from ffprobe info and file stats, and saves it to JSON.
        """
        logger.info(f"Extracting metadata for {video_path.name}")
        
        try:
            stat = video_path.stat()
            stream = ffprobe_info.get("streams", [{}])[0]
            format_info = ffprobe_info.get("format", {})
            
            # FPS calculation
            fps_str = stream.get("avg_frame_rate", "0/1")
            if "/" in fps_str:
                num, den = fps_str.split("/")
                fps = round(float(num) / float(den), 2) if float(den) > 0 else 0
            else:
                fps = float(fps_str)
                
            duration = float(format_info.get("duration", stream.get("duration", 0)))
            width = int(stream.get("width", 0))
            height = int(stream.get("height", 0))
            
            metadata = {
                "upload_id": upload_id,
                "video_name": video_path.name,
                "duration_seconds": duration,
                "fps": fps,
                "resolution": f"{width}x{height}",
                "codec": stream.get("codec_name", "unknown"),
                "frames": int(duration * fps) if duration and fps else 0,
                "size_bytes": stat.st_size,
                "aspect_ratio": f"{width}:{height}" if width and height else "unknown",
                "creation_time": datetime.datetime.fromtimestamp(stat.st_ctime).isoformat(),
                "modification_time": datetime.datetime.fromtimestamp(stat.st_mtime).isoformat(),
            }
            
            metadata_file = settings.METADATA_DIR / f"{upload_id}_metadata.json"
            with open(metadata_file, "w") as f:
                json.dump(metadata, f, indent=4)
                
            logger.debug(f"Metadata saved to {metadata_file}")
            return metadata_file
            
        except Exception as e:
            logger.error(f"Failed to extract metadata for {video_path}: {str(e)}")
            raise

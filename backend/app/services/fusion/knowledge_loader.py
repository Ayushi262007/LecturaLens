import json
from pathlib import Path
from typing import Dict, Any
from backend.app.core.logger import logger
from backend.app.core.exceptions import VideoProcessingError

class KnowledgeLoader:
    """
    Service responsible for loading structured metadata from previous pipeline phases.
    Why it exists: Phase 5 needs to ingest both Speech (Phase 3) and Vision (Phase 4) outputs to fuse them.
    Responsibilities: Load and validate JSON metadata from the processed directories.
    How it connects: First step of the Multimodal Knowledge Fusion Engine (Phase 5).
    Future AI Modules: Crucial for RAG, as it ensures the input data structures are well-formed before embedding.
    """

    @staticmethod
    def load_json_metadata(file_path: Path) -> Dict[str, Any]:
        """
        Loads a JSON metadata file from disk into a Python dictionary.
        """
        if not file_path.exists():
            logger.error(f"Metadata file not found: {file_path}")
            raise FileNotFoundError(f"Metadata file {file_path} does not exist.")
            
        logger.info(f"Loading knowledge metadata from {file_path.name}")
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            logger.debug(f"Successfully loaded metadata from {file_path.name}")
            return data
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON metadata in {file_path}: {e}")
            raise VideoProcessingError(f"Corrupted JSON metadata: {e}")
        except Exception as e:
            logger.error(f"Unexpected error loading metadata {file_path}: {e}")
            raise VideoProcessingError(f"Error loading metadata: {e}")

    @classmethod
    def load_multimodal_context(cls, upload_id: str, metadata_dir: Path) -> Dict[str, Any]:
        """
        Loads both speech and vision metadata for a given upload_id.
        """
        speech_file = metadata_dir / f"{upload_id}_speech.json"
        vision_file = metadata_dir / f"{upload_id}_vision.json"
        
        context = {
            "upload_id": upload_id,
            "speech": {},
            "vision": {}
        }
        
        if speech_file.exists():
            context["speech"] = cls.load_json_metadata(speech_file)
        else:
            logger.warning(f"No speech metadata found for {upload_id}")
            
        if vision_file.exists():
            context["vision"] = cls.load_json_metadata(vision_file)
        else:
            logger.warning(f"No vision metadata found for {upload_id}")
            
        return context

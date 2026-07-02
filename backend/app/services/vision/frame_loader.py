import cv2
import numpy as np
from pathlib import Path
from typing import List, Generator
from backend.app.core.logger import logger
from backend.app.core.exceptions import VideoProcessingError

class FrameLoader:
    """
    Service responsible for loading extracted frames from disk into memory.
    Why it exists: Downstream computer vision models (OCR, CLIP, BLIP) require image arrays or PIL Objects.
    Responsibilities: Provide an efficient generator to yield frames one by one to avoid OOM errors.
    How it connects: Acts as the data ingress point for the Visual Understanding Pipeline (Phase 4).
    Future AI Modules: Can be adapted to apply basic tensor normalizations before hitting PyTorch models.
    """

    @staticmethod
    def load_frame(frame_path: Path) -> np.ndarray:
        """
        Loads a single frame from disk using OpenCV.
        Returns the image as an RGB NumPy array.
        """
        if not frame_path.exists():
            logger.error(f"Frame file not found: {frame_path}")
            raise FileNotFoundError(f"Frame file {frame_path} does not exist.")
            
        try:
            # Load the image using OpenCV (BGR format by default)
            image_bgr = cv2.imread(str(frame_path))
            if image_bgr is None:
                raise ValueError("OpenCV failed to decode image.")
                
            # Convert to RGB because most deep learning models (CLIP, BLIP) expect RGB format
            image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
            return image_rgb
        except Exception as e:
            logger.error(f"Failed to load frame {frame_path}: {e}")
            raise VideoProcessingError(f"Error loading frame: {e}")

    @staticmethod
    def frame_generator(frames_dir: Path) -> Generator[tuple[Path, np.ndarray], None, None]:
        """
        Memory-efficient generator that yields (frame_path, image_array).
        Crucial for processing thousands of frames without crashing RAM.
        """
        if not frames_dir.exists() or not frames_dir.is_dir():
            logger.error(f"Frames directory not found: {frames_dir}")
            raise FileNotFoundError(f"Frames directory {frames_dir} does not exist.")
            
        # Get all jpg/png files and sort them chronologically
        frame_paths = sorted([p for p in frames_dir.iterdir() if p.suffix.lower() in [".jpg", ".jpeg", ".png"]])
        logger.info(f"Found {len(frame_paths)} frames to load in {frames_dir.name}")
        
        for path in frame_paths:
            try:
                rgb_image = FrameLoader.load_frame(path)
                yield path, rgb_image
            except Exception as e:
                logger.warning(f"Skipping corrupted frame {path}: {e}")
                continue

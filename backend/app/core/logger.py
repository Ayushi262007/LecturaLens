import logging
import sys
from backend.app.core.config import settings

def setup_logger(name: str = "ai_video_system") -> logging.Logger:
    """
    Configures and returns a custom logger with both console and file handlers.
    Why it exists: To provide a centralized logging mechanism across the system.
    Responsibilities: Formatting logs, routing to stdout and file, managing log levels.
    How it connects: Imported by every service and API router to trace execution.
    Future AI Modules: Essential for tracking inference times, model loading errors, and RAG retrieval logs.
    """
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        logger.setLevel(logging.DEBUG)
        
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        
        # Console Handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        
        # File Handler
        settings.LOGS_DIR.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(settings.LOGS_DIR / "app.log")
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
        
    return logger

logger = setup_logger()

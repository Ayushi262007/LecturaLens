import logging
import json
import sys
from datetime import datetime, timezone
from backend.app.core.config import settings

class StructuredFormatter(logging.Formatter):
    """
    Module 8: Structured JSON Logging.
    Why it exists: Plain text logs are unsearchable. JSON logs integrate with ELK/Datadog/CloudWatch.
    """
    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "module": record.module,
            "message": record.getMessage(),
        }
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_entry)

def setup_structured_logger(name: str = "ai_video_prod") -> logging.Logger:
    """Creates a production-grade structured JSON logger."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.DEBUG)
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(StructuredFormatter())
        logger.addHandler(handler)

        settings.LOGS_DIR.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(settings.LOGS_DIR / "structured.jsonl")
        file_handler.setFormatter(StructuredFormatter())
        logger.addHandler(file_handler)
    return logger

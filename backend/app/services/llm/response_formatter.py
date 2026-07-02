from typing import Dict, Any, List
from backend.app.core.logger import logger

class ResponseFormatter:
    """
    Module 11: Wraps the raw text answer into a strict Pydantic JSON schema.
    Why it exists: The frontend needs structured data (Answer + Citations + Confidence), not just a raw string.
    """
    @staticmethod
    def format(answer: str, citations: List[dict], confidence: float) -> Dict[str, Any]:
        logger.info("Formatting response payload")
        return {
            "answer": answer,
            "citations": citations,
            "confidence": confidence,
            "related_concepts": []
        }

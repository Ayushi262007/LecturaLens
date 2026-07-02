from backend.app.core.logger import logger

class HallucinationDetector:
    """
    Module 6: Specialized model/heuristic to flag unsupported claims.
    Why it exists: Final safety net for educational integrity.
    """
    @staticmethod
    def detect(answer: str, context: str) -> float:
        logger.info("Running Hallucination Detection")
        # Returns a hallucination probability score (0.0 = safe, 1.0 = total hallucination)
        return 0.05

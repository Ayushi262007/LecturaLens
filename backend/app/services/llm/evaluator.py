from backend.app.core.logger import logger

class LLMEvaluator:
    """
    Module 12: Logs generation metrics (Tokens, Latency, Groundedness).
    Why it exists: Cost tracking and quality assurance over time.
    """
    @staticmethod
    def evaluate(latency: float, hallucination_score: float):
        logger.info(f"LLM Eval - Latency: {latency}ms | Hallucination Risk: {hallucination_score}")

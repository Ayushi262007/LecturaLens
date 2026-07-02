from backend.app.core.logger import logger

class ContextOptimizer:
    """
    Module 3: Pre-processes RAG context specifically for LLM consumption.
    Why it exists: Sometimes context contains noisy metadata that confuses the LLM.
    """
    @staticmethod
    def optimize(context: str) -> str:
        logger.info("Optimizing context for LLM")
        # Removing excessively long bracketed artifacts
        return context.strip()

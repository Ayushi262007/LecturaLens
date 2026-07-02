from backend.app.core.logger import logger

class ContextCompressor:
    """
    Module 10: Compresses the context to fit within LLM token limits (e.g. LLMLingua).
    Why it exists: RAG can fetch thousands of tokens. Compressing saves money and prevents "Lost in the Middle" LLM syndrome.
    """
    @staticmethod
    def compress(context: str, max_tokens: int = 2000) -> str:
        logger.info(f"Compressing context to under {max_tokens} tokens")
        # Simplistic character cutoff for mock
        return context[:max_tokens*4]

from backend.app.core.logger import logger
from backend.app.services.llm.provider_layer import LLMProviderLayer

class FlashcardGenerator:
    """
    Module 8: Generates Anki-style Q&A flashcards.
    Why it exists: Active recall is critical for learning.
    """
    def __init__(self, provider: LLMProviderLayer):
        self.provider = provider

    def generate_flashcards(self, context: str) -> list:
        logger.info("Generating flashcards")
        # Mocking LLM structured output
        return [{"q": "What minimizes error?", "a": "Backpropagation"}]

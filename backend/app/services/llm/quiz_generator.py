from backend.app.core.logger import logger
from backend.app.services.llm.provider_layer import LLMProviderLayer

class QuizGenerator:
    """
    Module 9: Generates Multiple Choice Questions (MCQs).
    Why it exists: Formative assessment.
    """
    def __init__(self, provider: LLMProviderLayer):
        self.provider = provider

    def generate_quiz(self, context: str) -> list:
        logger.info("Generating quiz questions")
        return [{"question": "What is 2+2?", "options": ["3", "4"], "answer": "4"}]

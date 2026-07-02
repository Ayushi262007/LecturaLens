from backend.app.core.logger import logger
from backend.app.services.llm.provider_layer import LLMProviderLayer

class EducationalNoteGenerator:
    """
    Module 7: Generates structured, readable notes from transcripts.
    Why it exists: Students need summaries formatted as Cornell Notes or bullet points.
    """
    def __init__(self, provider: LLMProviderLayer):
        self.provider = provider

    def generate_notes(self, context: str) -> str:
        logger.info("Generating educational notes")
        prompt = f"Summarize this context into educational bullet points:\n{context}"
        return self.provider.generate(prompt)

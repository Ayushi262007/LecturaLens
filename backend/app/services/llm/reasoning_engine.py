from backend.app.core.logger import logger
from backend.app.services.llm.provider_layer import LLMProviderLayer

class ReasoningEngine:
    """
    Module 4: Orchestrates the core QA logic.
    Why it exists: Houses the specific reasoning strategies (e.g. Chain of Thought).
    """
    def __init__(self, provider: LLMProviderLayer):
        self.provider = provider

    def answer(self, prompt: str) -> str:
        logger.info("Executing Reasoning Engine")
        # Could implement Chain-of-Thought prepending here
        return self.provider.generate(prompt)

from backend.app.core.logger import logger

class LLMProviderLayer:
    """
    Module 2: Abstract wrapper for calling external LLMs (OpenAI, Gemini, Ollama).
    Why it exists: Prevents vendor lock-in. If OpenAI goes down, we swap to Gemini with one config change.
    """
    def __init__(self, provider: str = "openai"):
        self.provider = provider
        logger.info(f"Initialized LLM Provider Layer: {self.provider}")

    def generate(self, prompt: str) -> str:
        logger.info(f"Generating LLM response using {self.provider}")
        # Mocking API call
        return "Based on the context, backpropagation is used to minimize error."

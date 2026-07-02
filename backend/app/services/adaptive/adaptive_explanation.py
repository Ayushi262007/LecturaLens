from typing import Dict, Any
from backend.app.core.logger import logger
from backend.app.services.llm.difficulty_adapter import DifficultyAdapter
from backend.app.services.llm.provider_layer import LLMProviderLayer

class AdaptiveExplanationEngine:
    """
    Module 4: Generates explanations tailored to the learner's current knowledge level.
    Why it exists: A PhD student and a freshman need fundamentally different explanations of the same topic.
    Responsibilities: Accept a topic + context, inject learner level, forward to LLM Provider.
    How it connects: Extends Phase 7 (LLM Reasoning) with learner-level adaptation from Phase 8 profiles.
    """

    def __init__(self):
        self.provider = LLMProviderLayer()

    def explain(self, topic: str, context: str, learner_level: str) -> str:
        """
        Generates an adaptive explanation of a topic for the given learner level.
        """
        logger.info(f"Generating adaptive explanation for topic='{topic}', level='{learner_level}'")
        base_prompt = (
            f"Explain the concept of '{topic}' using only the following context:\n"
            f"{context}\n"
        )
        adapted_prompt = DifficultyAdapter.adapt(base_prompt, learner_level)
        return self.provider.generate(adapted_prompt)

from backend.app.core.logger import logger

class DifficultyAdapter:
    """
    Module 10: Modifies prompts to adapt tone/vocabulary for specific learner levels.
    Why it exists: A freshman needs a different explanation than a PhD student.
    """
    @staticmethod
    def adapt(prompt: str, level: str) -> str:
        logger.info(f"Adapting prompt for difficulty: {level}")
        instructions = {
            "beginner": "Explain using simple analogies suitable for a high school student.",
            "advanced": "Use rigorous academic terminology and mathematical proofs."
        }
        return f"{instructions.get(level, '')}\n\n{prompt}"

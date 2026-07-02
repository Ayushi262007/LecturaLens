from typing import Dict, Any, List
from backend.app.core.logger import logger
from backend.app.services.llm.quiz_generator import QuizGenerator
from backend.app.services.llm.provider_layer import LLMProviderLayer

class IntelligentQuizScheduler:
    """
    Module 6: Schedules adaptive quizzes on the learner's weakest topics first.
    Why it exists: Randomized quizzes are inefficient. Targeted quizzes accelerate mastery.
    Responsibilities: Select the weakest topic, generate a quiz, record the attempt in history.
    How it connects: Uses Phase 7 QuizGenerator, reads weak_topics from profile.
    """

    def __init__(self):
        self.quiz_gen = QuizGenerator(LLMProviderLayer())

    def schedule_quiz(self, profile: Dict[str, Any], context: str) -> Dict[str, Any]:
        """
        Generates a quiz for the learner's weakest topic and returns it.
        """
        weak_topics: List[str] = profile.get("weak_topics", ["general"])
        target_topic = weak_topics[0] if weak_topics else "general"
        logger.info(f"Scheduling quiz for topic='{target_topic}' for learner={profile.get('learner_id')}")

        questions = self.quiz_gen.generate_quiz(context)
        quiz_session = {
            "topic": target_topic,
            "questions": questions,
            "score": None  # Score is null until learner completes it
        }
        return quiz_session

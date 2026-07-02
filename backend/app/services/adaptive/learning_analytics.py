from typing import Dict, Any
from backend.app.core.logger import logger

class LearningAnalytics:
    """
    Module 8: Computes a statistical summary of learner progress.
    Why it exists: Learners need objective evidence of growth to stay motivated.
    Responsibilities: Compute overall mastery, quiz accuracy, lectures completed.
    How it connects: Reads all profile fields and returns a structured analytics dictionary.
    Future: Persist time-series data to PostgreSQL for trend analysis and charting.
    """

    @staticmethod
    def compute(profile: Dict[str, Any]) -> Dict[str, Any]:
        """
        Returns a snapshot of the learner's overall performance statistics.
        """
        logger.info(f"Computing analytics for {profile.get('learner_id')}")
        mastery: Dict[str, float] = profile.get("mastery_scores", {})
        quiz_history = profile.get("quiz_history", [])
        completed = profile.get("completed_lectures", [])

        overall_mastery = round(sum(mastery.values()) / len(mastery), 3) if mastery else 0.0
        quiz_accuracy = round(
            sum(q.get("score", 0.0) for q in quiz_history) / len(quiz_history), 3
        ) if quiz_history else 0.0

        analytics = {
            "overall_mastery": overall_mastery,
            "quiz_accuracy": quiz_accuracy,
            "lectures_completed": len(completed),
            "topics_mastered": [t for t, s in mastery.items() if s >= 0.8],
            "topics_struggling": profile.get("weak_topics", [])
        }
        logger.debug(f"Analytics computed: {analytics}")
        return analytics

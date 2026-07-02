from typing import Dict, Any, List
from backend.app.core.logger import logger

MASTERY_THRESHOLD = 0.6

class WeakTopicDetector:
    """
    Module 3: Identifies topics where mastery falls below the acceptable threshold.
    Why it exists: The study planner and recommendation engine must know what to prioritize.
    Responsibilities: Flag topics with mastery < MASTERY_THRESHOLD as weak topics.
    How it connects: Reads mastery_scores from KnowledgeStateEstimator, writes weak_topics to profile.
    """

    @staticmethod
    def detect(profile: Dict[str, Any]) -> List[str]:
        """Returns a sorted list of weak topics (lowest mastery first)."""
        mastery: Dict[str, float] = profile.get("mastery_scores", {})
        weak = {t: s for t, s in mastery.items() if s < MASTERY_THRESHOLD}
        sorted_weak = sorted(weak, key=lambda t: weak[t])
        profile["weak_topics"] = sorted_weak
        logger.info(f"Weak topics for {profile.get('learner_id')}: {sorted_weak}")
        return sorted_weak

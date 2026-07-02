from typing import Dict, Any, List
from backend.app.core.logger import logger

class KnowledgeStateEstimator:
    """
    Module 2: Estimates how well a learner knows each topic using quiz history.
    Why it exists: Without modeling what the learner already knows, every explanation is generic.
    Responsibilities: Compute per-topic mastery scores (0.0–1.0) using weighted rolling averages.
    How it connects: Reads quiz_history from LearnerProfileManager and writes mastery_scores.
    Future: Can be replaced with a Bayesian Knowledge Tracing (BKT) model for research-grade accuracy.
    """

    @staticmethod
    def estimate(profile: Dict[str, Any]) -> Dict[str, float]:
        """
        Computes mastery scores per topic from quiz history.
        Formula: rolling weighted average where recent answers have higher weight.
        """
        logger.info(f"Estimating knowledge state for {profile.get('learner_id')}")
        quiz_history: List[Dict] = profile.get("quiz_history", [])
        
        topic_scores: Dict[str, List[float]] = {}
        for record in quiz_history:
            topic = record.get("topic", "general")
            score = record.get("score", 0.0)
            topic_scores.setdefault(topic, []).append(score)

        mastery = {}
        for topic, scores in topic_scores.items():
            # Exponentially weighted: last score counts most
            n = len(scores)
            weights = [2 ** i for i in range(n)]
            mastery[topic] = round(
                sum(s * w for s, w in zip(scores, weights)) / sum(weights), 3
            )

        profile["mastery_scores"] = mastery
        logger.debug(f"Mastery scores: {mastery}")
        return mastery

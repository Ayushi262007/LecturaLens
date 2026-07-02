from typing import Dict, Any, List
from backend.app.core.logger import logger

class RecommendationEngine:
    """
    Module 9: Recommends lectures, topics, and resources based on the learner's profile.
    Why it exists: Passive consumption of random content is ineffective. The system must guide learners.
    Responsibilities: Match weak topics to available lectures, rank by relevance.
    How it connects: Reads weak_topics and completed_lectures from the learner profile.
    Future: Use CLIP or Sentence Transformers to perform semantic matching against the lecture knowledge graph.
    """

    # In production, this would be dynamically pulled from the DB/knowledge graph.
    LECTURE_CATALOG = [
        {"id": "lec_001", "topic": "Neural Network", "difficulty": "beginner"},
        {"id": "lec_002", "topic": "Backpropagation", "difficulty": "intermediate"},
        {"id": "lec_003", "topic": "Convolutional Neural Network", "difficulty": "advanced"},
        {"id": "lec_004", "topic": "Machine Learning", "difficulty": "beginner"},
    ]

    @classmethod
    def recommend(cls, profile: Dict[str, Any], top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Returns the top-k recommended lectures based on weak topics and learner level.
        """
        logger.info(f"Generating recommendations for {profile.get('learner_id')}")
        weak_topics: List[str] = profile.get("weak_topics", [])
        completed: List[str] = profile.get("completed_lectures", [])
        level: str = profile.get("level", "beginner")

        # Filter: not completed and matches learner level or topics
        candidates = [
            lec for lec in cls.LECTURE_CATALOG
            if lec["id"] not in completed
            and (lec["difficulty"] == level or lec["topic"] in weak_topics)
        ]

        # Rank by weak topic priority (lectures covering the weakest topic first)
        def rank_score(lec: Dict) -> int:
            try:
                return weak_topics.index(lec["topic"])
            except ValueError:
                return len(weak_topics)

        candidates.sort(key=rank_score)
        recommendations = candidates[:top_k]
        logger.debug(f"Recommendations: {[r['id'] for r in recommendations]}")
        return recommendations

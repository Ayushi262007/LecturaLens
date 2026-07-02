from typing import Dict, Any, List
from datetime import datetime, timedelta
from backend.app.core.logger import logger

class PersonalizedStudyPlanner:
    """
    Module 5: Generates a personalized weekly study plan prioritizing weak topics.
    Why it exists: Self-directed learning without structure has low completion rates.
    Responsibilities: Produce a scheduled list of study sessions based on weak topics and lecture history.
    How it connects: Reads weak_topics and completed_lectures from the learner profile.
    Future: Integrate with a Calendar API or notification system for real-world deployment.
    """

    @staticmethod
    def generate_plan(profile: Dict[str, Any], num_days: int = 7) -> List[Dict[str, Any]]:
        """
        Builds a day-by-day study schedule prioritizing weak topics.
        """
        logger.info(f"Generating {num_days}-day study plan for {profile.get('learner_id')}")
        weak_topics: List[str] = profile.get("weak_topics", [])
        plan = []
        today = datetime.utcnow()

        # Cycle through weak topics across the days
        for i in range(num_days):
            day_date = (today + timedelta(days=i)).strftime("%Y-%m-%d")
            topic = weak_topics[i % len(weak_topics)] if weak_topics else "General Review"
            plan.append({
                "day": i + 1,
                "date": day_date,
                "focus_topic": topic,
                "activity": "Review lecture materials, attempt 5 flashcards, solve 2 quiz questions."
            })

        profile["study_plan"] = plan
        logger.debug(f"Study plan generated: {len(plan)} sessions")
        return plan

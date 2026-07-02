import json
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime
from backend.app.core.logger import logger
from backend.app.core.config import settings

PROFILES_DIR = settings.PROCESSED_DIR / "learner_profiles"

class LearnerProfileManager:
    """
    Module 1: Manages persistent learner profiles stored as JSON.
    Why it exists: Every adaptive decision (quiz difficulty, study plan) depends on knowing who the learner is.
    Responsibilities: Create, load, update, and validate learner profile documents.
    How it connects: All Phase 8 modules read/write from profiles managed by this class.
    Future: Replace JSON with PostgreSQL via SQLAlchemy for multi-user production scale.
    """

    @staticmethod
    def _profile_path(learner_id: str) -> Path:
        PROFILES_DIR.mkdir(parents=True, exist_ok=True)
        return PROFILES_DIR / f"{learner_id}.json"

    @classmethod
    def create_profile(cls, learner_id: str, name: str, level: str = "beginner") -> Dict[str, Any]:
        """Creates a new learner profile and persists it to disk."""
        profile = {
            "learner_id": learner_id,
            "name": name,
            "level": level,
            "created_at": datetime.utcnow().isoformat(),
            "completed_lectures": [],
            "quiz_history": [],
            "mastery_scores": {},
            "weak_topics": [],
            "study_plan": [],
            "flashcard_due_dates": {}
        }
        path = cls._profile_path(learner_id)
        with open(path, "w") as f:
            json.dump(profile, f, indent=4)
        logger.info(f"Profile created for learner: {learner_id}")
        return profile

    @classmethod
    def load_profile(cls, learner_id: str) -> Dict[str, Any]:
        """Loads an existing learner profile from disk."""
        path = cls._profile_path(learner_id)
        if not path.exists():
            logger.warning(f"Profile not found for {learner_id}, creating default.")
            return cls.create_profile(learner_id, name=learner_id)
        with open(path, "r") as f:
            return json.load(f)

    @classmethod
    def save_profile(cls, profile: Dict[str, Any]) -> None:
        """Persists an updated learner profile back to disk."""
        learner_id = profile.get("learner_id")
        path = cls._profile_path(learner_id)
        with open(path, "w") as f:
            json.dump(profile, f, indent=4)
        logger.debug(f"Profile saved for: {learner_id}")

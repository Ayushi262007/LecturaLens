from typing import Dict, Any, List
from datetime import datetime, timedelta
from backend.app.core.logger import logger

class FlashcardScheduler:
    """
    Module 7: Implements a Spaced Repetition System (SRS) for flashcard review scheduling.
    Why it exists: Spaced repetition is the most scientifically proven method for long-term memory retention.
    Responsibilities: Compute the next review date for each flashcard using a simplified SM-2 algorithm.
    How it connects: Reads/writes flashcard_due_dates in the learner profile.
    Future: Replace with the full SM-2 or FSRS (Free Spaced Repetition Scheduler) algorithm.
    """

    @staticmethod
    def get_due_flashcards(profile: Dict[str, Any]) -> List[str]:
        """
        Returns a list of flashcard IDs that are due for review today.
        """
        today = datetime.utcnow().date().isoformat()
        due_dates: Dict[str, str] = profile.get("flashcard_due_dates", {})
        due = [card_id for card_id, date in due_dates.items() if date <= today]
        logger.info(f"{len(due)} flashcards due for {profile.get('learner_id')}")
        return due

    @staticmethod
    def record_review(profile: Dict[str, Any], card_id: str, recalled: bool) -> str:
        """
        Records the outcome of a flashcard review and schedules the next review date.
        Simplified SM-2: interval doubles on success, resets to 1 day on failure.
        """
        due_dates: Dict[str, str] = profile.get("flashcard_due_dates", {})
        today = datetime.utcnow().date()

        if recalled:
            # Find current interval to double it
            current_due = due_dates.get(card_id)
            if current_due:
                days_interval = (datetime.fromisoformat(current_due).date() - today).days
                next_interval = max(days_interval, 1) * 2
            else:
                next_interval = 3
        else:
            next_interval = 1  # Forgot it → review tomorrow

        next_due = (today + timedelta(days=next_interval)).isoformat()
        due_dates[card_id] = next_due
        profile["flashcard_due_dates"] = due_dates
        logger.debug(f"Flashcard {card_id} next due: {next_due}")
        return next_due

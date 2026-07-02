from fastapi import APIRouter, status
from pydantic import BaseModel
from typing import List, Optional

from backend.app.core.logger import logger
from backend.app.services.adaptive.learner_profile import LearnerProfileManager
from backend.app.services.adaptive.knowledge_estimator import KnowledgeStateEstimator
from backend.app.services.adaptive.weak_topic_detector import WeakTopicDetector
from backend.app.services.adaptive.study_planner import PersonalizedStudyPlanner
from backend.app.services.adaptive.flashcard_scheduler import FlashcardScheduler
from backend.app.services.adaptive.learning_analytics import LearningAnalytics
from backend.app.services.adaptive.recommendation_engine import RecommendationEngine
from backend.app.services.adaptive.adaptive_explanation import AdaptiveExplanationEngine
from backend.app.services.adaptive.quiz_scheduler import IntelligentQuizScheduler

router = APIRouter()
_explanation_engine = AdaptiveExplanationEngine()
_quiz_scheduler = IntelligentQuizScheduler()

# --- Request Models ---
class CreateProfileRequest(BaseModel):
    learner_id: str
    name: str
    level: str = "beginner"

class QuizResultRequest(BaseModel):
    learner_id: str
    topic: str
    score: float  # 0.0 to 1.0

class ExplainRequest(BaseModel):
    learner_id: str
    topic: str
    context: str

class FlashcardReviewRequest(BaseModel):
    learner_id: str
    card_id: str
    recalled: bool

class StudyPlanRequest(BaseModel):
    learner_id: str
    num_days: int = 7

# --- Endpoints ---

@router.post("/learner/profile", status_code=status.HTTP_201_CREATED)
def create_profile(req: CreateProfileRequest):
    """Module 1: Create a new learner profile."""
    return LearnerProfileManager.create_profile(req.learner_id, req.name, req.level)

@router.get("/learner/profile/{learner_id}")
def get_profile(learner_id: str):
    """Module 1: Retrieve an existing learner profile."""
    return LearnerProfileManager.load_profile(learner_id)

@router.post("/learner/quiz-result")
def submit_quiz_result(req: QuizResultRequest):
    """Modules 2 & 3: Record quiz result and refresh knowledge state estimation."""
    profile = LearnerProfileManager.load_profile(req.learner_id)
    profile["quiz_history"].append({"topic": req.topic, "score": req.score})
    KnowledgeStateEstimator.estimate(profile)
    WeakTopicDetector.detect(profile)
    LearnerProfileManager.save_profile(profile)
    return {"mastery_scores": profile["mastery_scores"], "weak_topics": profile["weak_topics"]}

@router.post("/learner/explain")
def adaptive_explain(req: ExplainRequest):
    """Module 4: Generate a difficulty-adapted explanation for the learner."""
    profile = LearnerProfileManager.load_profile(req.learner_id)
    explanation = _explanation_engine.explain(req.topic, req.context, profile.get("level", "beginner"))
    return {"topic": req.topic, "level": profile.get("level"), "explanation": explanation}

@router.post("/learner/study-plan")
def get_study_plan(req: StudyPlanRequest):
    """Module 5: Generate a personalized study plan."""
    profile = LearnerProfileManager.load_profile(req.learner_id)
    KnowledgeStateEstimator.estimate(profile)
    WeakTopicDetector.detect(profile)
    plan = PersonalizedStudyPlanner.generate_plan(profile, req.num_days)
    LearnerProfileManager.save_profile(profile)
    return {"learner_id": req.learner_id, "study_plan": plan}

@router.get("/learner/flashcards/due/{learner_id}")
def get_due_flashcards(learner_id: str):
    """Module 7: Get flashcards due for review today."""
    profile = LearnerProfileManager.load_profile(learner_id)
    return {"due_cards": FlashcardScheduler.get_due_flashcards(profile)}

@router.post("/learner/flashcards/review")
def record_flashcard_review(req: FlashcardReviewRequest):
    """Module 7: Record flashcard review outcome and schedule next review."""
    profile = LearnerProfileManager.load_profile(req.learner_id)
    next_due = FlashcardScheduler.record_review(profile, req.card_id, req.recalled)
    LearnerProfileManager.save_profile(profile)
    return {"card_id": req.card_id, "next_due": next_due}

@router.get("/learner/analytics/{learner_id}")
def get_analytics(learner_id: str):
    """Module 8: Get full learning analytics for a learner."""
    profile = LearnerProfileManager.load_profile(learner_id)
    KnowledgeStateEstimator.estimate(profile)
    WeakTopicDetector.detect(profile)
    return LearningAnalytics.compute(profile)

@router.get("/learner/recommendations/{learner_id}")
def get_recommendations(learner_id: str, top_k: int = 3):
    """Module 9: Get personalized lecture recommendations."""
    profile = LearnerProfileManager.load_profile(learner_id)
    KnowledgeStateEstimator.estimate(profile)
    WeakTopicDetector.detect(profile)
    return {"recommendations": RecommendationEngine.recommend(profile, top_k)}

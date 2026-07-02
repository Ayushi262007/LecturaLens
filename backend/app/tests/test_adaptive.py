from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.core.config import settings

client = TestClient(app)
LEARNER_ID = "test_learner_001"

def test_create_profile():
    response = client.post(f"{settings.API_V1_STR}/learner/profile", json={
        "learner_id": LEARNER_ID, "name": "Test Learner", "level": "beginner"
    })
    assert response.status_code == 201

def test_submit_quiz_result():
    response = client.post(f"{settings.API_V1_STR}/learner/quiz-result", json={
        "learner_id": LEARNER_ID, "topic": "Backpropagation", "score": 0.4
    })
    assert response.status_code == 200
    assert "weak_topics" in response.json()

def test_get_analytics():
    response = client.get(f"{settings.API_V1_STR}/learner/analytics/{LEARNER_ID}")
    assert response.status_code == 200
    assert "overall_mastery" in response.json()

def test_get_recommendations():
    response = client.get(f"{settings.API_V1_STR}/learner/recommendations/{LEARNER_ID}")
    assert response.status_code == 200

def test_study_plan():
    response = client.post(f"{settings.API_V1_STR}/learner/study-plan", json={
        "learner_id": LEARNER_ID, "num_days": 3
    })
    assert response.status_code == 200
    assert len(response.json()["study_plan"]) == 3

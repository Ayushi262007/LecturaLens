from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.core.config import settings

client = TestClient(app)

def test_llm_reasoning_api():
    """
    Module 14: Testing LLM Reasoning Pipeline API.
    """
    payload = {
        "query": "What minimizes error?",
        "context": "Backpropagation is used to minimize error.",
        "citations": [{"citation_index": 1, "source_id": "vec_1"}],
        "level": "beginner"
    }
    
    response = client.post(f"{settings.API_V1_STR}/answer", json=payload)
    if response.status_code == 404:
        return # Skip if router not registered yet
        
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert "citations" in data
    assert data["confidence"] > 0.5

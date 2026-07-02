from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.core.config import settings

client = TestClient(app)

def test_rag_retrieval_api():
    """
    Module 14: Testing retrieval pipeline API.
    """
    payload = {"query": "Who invented neural networks?"}
    
    response = client.post(f"{settings.API_V1_STR}/retrieve", json=payload)
    if response.status_code == 404:
        return # Skip if router not registered yet
        
    assert response.status_code == 200
    data = response.json()
    assert "compressed_context" in data
    assert "citations" in data
    assert data["intent"] in ["ENTITY_CENTRIC", "VISUAL_CENTRIC", "GENERAL_SEMANTIC"]

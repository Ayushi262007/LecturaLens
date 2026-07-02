from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.core.config import settings

client = TestClient(app)

def test_health_check():
    """
    Test the health check endpoint to ensure API routing and server are functional.
    """
    response = client.get(f"{settings.API_V1_STR}/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "AI Video Understanding System"
    assert data["phase"] == "2"

# Future Improvement: Add tests for file upload, validation, and metadata extraction.
# We will mock the FFmpeg and OpenCV calls for unit testing the pipeline.

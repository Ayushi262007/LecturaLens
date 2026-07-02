from fastapi import APIRouter, Request, HTTPException, status
from backend.app.core.logger import logger

router = APIRouter()

@router.get("/gateway/status")
async def gateway_status():
    """
    Module 2: API Gateway health and routing status.
    Why it exists: Load balancers need a dedicated gateway probe separate from /health.
    """
    return {"gateway": "active", "version": "v1", "status": "healthy"}

class APIGateway:
    """
    Centralized request routing, versioning, and traffic management.
    Why it exists: Production APIs must support versioned routing and canary deployments.
    """
    @staticmethod
    async def validate_request(request: Request):
        content_type = request.headers.get("content-type", "")
        if request.method == "POST" and "json" not in content_type and "multipart" not in content_type:
            raise HTTPException(status_code=415, detail="Unsupported Media Type")

from fastapi import APIRouter
from backend.app.core.logger import logger

router = APIRouter()

@router.get("/health", status_code=200)
async def health_check():
    """
    Health check endpoint.
    Why it exists: To allow load balancers and orchestrators (like Kubernetes) to verify app status.
    Responsibilities: Return a 200 OK status with basic service info.
    How it connects: Registered in main.py as part of the API.
    Future AI Modules: Will be expanded to check GPU availability, model loading status, and vector DB connectivity.
    """
    logger.debug("Health check endpoint called")
    return {"status": "ok", "service": "AI Video Understanding System", "phase": "2"}

from fastapi import APIRouter, Depends, status
from typing import Dict
from backend.app.core.auth import AuthService, get_current_user
from backend.app.core.cache import CacheLayer
from backend.app.core.metrics import MetricsCollector
from backend.app.core.model_serving import ModelServingLayer
from backend.app.core.task_manager import BackgroundTaskManager
from backend.app.core.logger import logger
from pydantic import BaseModel

router = APIRouter()

class TokenRequest(BaseModel):
    user_id: str
    role: str = "user"

class TaskStatusRequest(BaseModel):
    task_id: str

@router.post("/auth/token")
def create_token(req: TokenRequest):
    """Generate a JWT token for API authentication."""
    token = AuthService.create_token(req.user_id, req.role)
    return {"access_token": token, "token_type": "bearer"}

@router.get("/platform/metrics")
def get_metrics(user: Dict = Depends(get_current_user)):
    """Expose Prometheus-style metrics for monitoring dashboards."""
    return MetricsCollector.get_metrics()

@router.get("/platform/cache/stats")
def cache_stats(user: Dict = Depends(get_current_user)):
    """Return cache utilization statistics."""
    return CacheLayer.stats()

@router.delete("/platform/cache")
def clear_cache(user: Dict = Depends(get_current_user)):
    """Flush the entire cache. Use with caution."""
    CacheLayer.clear()
    return {"status": "Cache cleared"}

@router.get("/platform/models")
def list_models(user: Dict = Depends(get_current_user)):
    """List all registered models in the serving layer."""
    return {"models": ModelServingLayer.list_models()}

@router.get("/platform/tasks/{task_id}")
def get_task(task_id: str, user: Dict = Depends(get_current_user)):
    """Get the status of a background processing task."""
    return BackgroundTaskManager.get_task_status(task_id)

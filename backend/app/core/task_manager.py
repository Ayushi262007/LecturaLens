import json
from pathlib import Path
from typing import Dict, Any
from backend.app.core.logger import logger
from backend.app.core.config import settings

TASK_STORE = settings.PROCESSED_DIR / "tasks"

class BackgroundTaskManager:
    """
    Module 4: Background Task Processing.
    Why it exists: AI inference (embedding, graph building) takes minutes. HTTP requests must return instantly.
    Future: Replace with Celery + Redis for distributed task queues.
    """

    @staticmethod
    def submit_task(task_id: str, task_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        TASK_STORE.mkdir(parents=True, exist_ok=True)
        task = {"task_id": task_id, "type": task_type, "status": "PENDING", "params": params, "result": None}
        with open(TASK_STORE / f"{task_id}.json", "w") as f:
            json.dump(task, f, indent=4)
        logger.info(f"Task submitted: {task_id} ({task_type})")
        return task

    @staticmethod
    def get_task_status(task_id: str) -> Dict[str, Any]:
        path = TASK_STORE / f"{task_id}.json"
        if not path.exists():
            return {"task_id": task_id, "status": "NOT_FOUND"}
        with open(path) as f:
            return json.load(f)

    @staticmethod
    def complete_task(task_id: str, result: Any):
        path = TASK_STORE / f"{task_id}.json"
        if path.exists():
            with open(path) as f:
                task = json.load(f)
            task["status"] = "COMPLETED"
            task["result"] = result
            with open(path, "w") as f:
                json.dump(task, f, indent=4)

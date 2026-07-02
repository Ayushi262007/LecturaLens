import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any
from backend.app.core.logger import logger
from backend.app.core.config import settings

EXPERIMENTS_DIR = settings.PROCESSED_DIR / "experiments"

class ExperimentTracker:
    """
    Module 11: Tracks and persists experiment runs with their configs and metrics.
    Why it exists: Reproducibility is a first-class citizen in research.
    """

    @staticmethod
    def log_run(experiment_name: str, config: Dict[str, Any], metrics: Dict[str, Any]) -> Path:
        EXPERIMENTS_DIR.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        run_id = f"{experiment_name}_{timestamp}"
        run_data = {"run_id": run_id, "experiment": experiment_name,
                    "timestamp": datetime.utcnow().isoformat(), "config": config, "metrics": metrics}
        path = EXPERIMENTS_DIR / f"{run_id}.json"
        with open(path, "w") as f:
            json.dump(run_data, f, indent=4)
        logger.info(f"Experiment run logged: {run_id}")
        return path

    @staticmethod
    def list_runs() -> list:
        EXPERIMENTS_DIR.mkdir(parents=True, exist_ok=True)
        runs = []
        for p in sorted(EXPERIMENTS_DIR.glob("*.json")):
            with open(p) as f:
                runs.append(json.load(f))
        return runs

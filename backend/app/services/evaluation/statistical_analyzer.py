from typing import List, Dict, Any
from backend.app.core.logger import logger

class StatisticalAnalyzer:
    """
    Module 10: Performs descriptive statistics on evaluation metric arrays.
    Why it exists: Single-run numbers are not publication-ready. We need confidence intervals and variance.
    Responsibilities: Compute mean, std, min, max, and coefficient of variation for any metric list.
    How it connects: Post-processes the raw number arrays returned by any evaluator.
    """

    @staticmethod
    def describe(metric_name: str, values: List[float]) -> Dict[str, float]:
        if not values:
            return {}
        n = len(values)
        mean = sum(values) / n
        variance = sum((v - mean) ** 2 for v in values) / n
        std = variance ** 0.5
        cv = std / mean if mean > 0 else 0.0

        stats = {
            "metric": metric_name,
            "n": n,
            "mean": round(mean, 4),
            "std": round(std, 4),
            "min": round(min(values), 4),
            "max": round(max(values), 4),
            "cv": round(cv, 4),
        }
        logger.info(f"Statistical Analysis for '{metric_name}': {stats}")
        return stats

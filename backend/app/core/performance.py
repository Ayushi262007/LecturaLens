import time
from typing import Callable
from backend.app.core.logger import logger
from backend.app.core.metrics import MetricsCollector
from backend.app.core.cache import CacheLayer

class PerformanceOptimizer:
    """
    Module 13: Performance Optimization utilities.
    Why it exists: AI inference is expensive. We must measure and minimize redundant compute.
    """

    @staticmethod
    def timed(func: Callable) -> Callable:
        """Decorator that logs execution time and records it in metrics."""
        def wrapper(*args, **kwargs):
            start = time.time()
            result = func(*args, **kwargs)
            elapsed_ms = round((time.time() - start) * 1000, 2)
            MetricsCollector.observe_latency(func.__name__, elapsed_ms)
            logger.debug(f"{func.__name__} executed in {elapsed_ms}ms")
            return result
        wrapper.__name__ = func.__name__
        return wrapper

    @staticmethod
    def cached_call(namespace: str, key: str, compute_fn: Callable):
        """Execute compute_fn only if result is not cached."""
        cached = CacheLayer.get(namespace, key)
        if cached is not None:
            return cached
        result = compute_fn()
        CacheLayer.set(namespace, key, result)
        return result

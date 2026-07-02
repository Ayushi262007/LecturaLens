import time
from typing import Dict
from backend.app.core.logger import logger

class MetricsCollector:
    """
    Module 7: Monitoring & Observability.
    Why it exists: Production AI systems must expose latency, error rates, and throughput metrics.
    Future: Replace with Prometheus client_python + Grafana dashboards.
    """
    _counters: Dict[str, int] = {}
    _histograms: Dict[str, list] = {}

    @classmethod
    def increment(cls, metric: str, value: int = 1):
        cls._counters[metric] = cls._counters.get(metric, 0) + value

    @classmethod
    def observe_latency(cls, metric: str, duration_ms: float):
        cls._histograms.setdefault(metric, []).append(duration_ms)

    @classmethod
    def get_metrics(cls) -> Dict:
        summary = {"counters": dict(cls._counters), "histograms": {}}
        for name, values in cls._histograms.items():
            if values:
                summary["histograms"][name] = {
                    "count": len(values),
                    "avg_ms": round(sum(values) / len(values), 2),
                    "p99_ms": round(sorted(values)[int(len(values) * 0.99)] if len(values) > 1 else values[0], 2),
                }
        return summary

    @classmethod
    def reset(cls):
        cls._counters.clear()
        cls._histograms.clear()

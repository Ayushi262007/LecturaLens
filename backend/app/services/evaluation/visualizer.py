import json
from pathlib import Path
from typing import Dict, Any, List
from backend.app.core.logger import logger
from backend.app.core.config import settings

REPORTS_DIR = settings.PROCESSED_DIR / "reports"

class Visualizer:
    """
    Module 12: Generates publication-quality chart data for evaluation metrics.
    Why it exists: Research papers and dashboards require structured chart payloads, not raw numbers.
    Responsibilities: Transform metric dictionaries into Plotly-compatible JSON chart specifications.
    How it connects: Consumes the output of any evaluator (Modules 2-8) and the Experiment Tracker (Module 11).
    Future: Integrate Matplotlib/Plotly rendering for direct PNG/SVG export.
    """

    @staticmethod
    def generate_bar_chart_data(title: str, metrics: Dict[str, float]) -> Dict[str, Any]:
        """
        Converts a flat metric dictionary into a Plotly-compatible bar chart spec.
        """
        logger.info(f"Generating bar chart data: {title}")
        chart = {
            "chart_type": "bar",
            "title": title,
            "x_labels": list(metrics.keys()),
            "y_values": list(metrics.values()),
            "x_axis": "Metric",
            "y_axis": "Score",
        }
        return chart

    @staticmethod
    def generate_comparison_chart(title: str, ablation_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Converts ablation study results into a grouped bar chart spec for comparing configs.
        """
        logger.info(f"Generating comparison chart: {title}")
        chart = {
            "chart_type": "grouped_bar",
            "title": title,
            "groups": [],
        }
        for result in ablation_results:
            chart["groups"].append({
                "config_name": result.get("config", "unknown"),
                "metrics": result.get("metrics", {}),
            })
        return chart

    @staticmethod
    def save_chart_data(chart: Dict[str, Any], name: str) -> Path:
        """Persists chart JSON to disk for frontend consumption or report embedding."""
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        path = REPORTS_DIR / f"{name}_chart.json"
        with open(path, "w") as f:
            json.dump(chart, f, indent=4)
        logger.debug(f"Chart data saved to {path}")
        return path

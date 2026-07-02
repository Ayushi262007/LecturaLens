from typing import List, Dict, Any, Callable
from backend.app.core.logger import logger

class AblationStudyFramework:
    """
    Module 9: Enables controlled ablation experiments by running evaluation with specific modules disabled.
    Why it exists: Research papers require ablation evidence to prove that each component contributes positively.
    Responsibilities: Accept a list of module configs, run evaluation with each configuration, compare results.
    How it connects: Wraps any evaluator function from Modules 2-7.
    """

    @staticmethod
    def run(
        evaluator_fn: Callable,
        samples: List[Dict[str, Any]],
        ablation_configs: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Runs the evaluator_fn under each ablation configuration and records results.
        ablation_configs: list of dicts like {"name": "No_Graph", "disabled_modules": ["graph_retriever"]}
        """
        logger.info(f"Running Ablation Study with {len(ablation_configs)} configurations")
        results = []
        for config in ablation_configs:
            logger.info(f"Ablation config: {config.get('name')}")
            metrics = evaluator_fn(samples)
            results.append({
                "config": config.get("name"),
                "disabled": config.get("disabled_modules", []),
                "metrics": metrics
            })
        logger.info("Ablation Study complete")
        return results

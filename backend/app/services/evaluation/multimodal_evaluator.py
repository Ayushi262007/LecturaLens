from typing import List, Dict, Any
from backend.app.core.logger import logger
from backend.app.services.evaluation.retrieval_evaluator import RetrievalEvaluator
from backend.app.services.evaluation.llm_evaluator import LLMEvaluator

class MultimodalEvaluator:
    """
    Module 8: Evaluates the full end-to-end multimodal pipeline (Speech + Vision + Fusion + RAG + LLM).
    Why it exists: Individual component metrics don't guarantee end-to-end system quality.
    Responsibilities: Run all sub-evaluators and produce a unified multimodal report.
    How it connects: Orchestrates Modules 2-7 on a unified benchmark sample set.
    """

    @staticmethod
    def evaluate(samples: List[Dict[str, Any]], k: int = 5) -> Dict[str, Any]:
        logger.info("Running End-to-End Multimodal Evaluation")
        report = {}

        # Retrieval sub-evaluation (samples need retrieved_ids + relevant_ids)
        retrieval_samples = [s for s in samples if "retrieved_ids" in s]
        if retrieval_samples:
            report["retrieval"] = RetrievalEvaluator.evaluate(retrieval_samples, k=k)

        # LLM generation sub-evaluation (samples need answer + ground_truth)
        llm_samples = [s for s in samples if "answer" in s]
        if llm_samples:
            report["llm"] = LLMEvaluator.evaluate(llm_samples)

        logger.info(f"Multimodal Evaluation Report: {report}")
        return report

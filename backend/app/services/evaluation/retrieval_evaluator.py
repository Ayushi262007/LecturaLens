from typing import List, Dict, Any
from backend.app.core.logger import logger

class RetrievalEvaluator:
    """
    Module 2: Evaluates retrieval quality using Recall@K, Precision@K, MRR, and NDCG.
    Why it exists: The RAG system is only as good as its retriever. We must quantify retrieval accuracy.
    Responsibilities: Accept retrieved docs + ground truth relevant docs, compute standard IR metrics.
    How it connects: Calls the Phase 6 RAG engine and compares results against the benchmark dataset.
    """

    @staticmethod
    def evaluate(samples: List[Dict[str, Any]], k: int = 5) -> Dict[str, float]:
        """
        Computes Recall@K, Precision@K and MRR for a set of retrieval samples.
        Each sample must have 'retrieved_ids' (list) and 'relevant_ids' (list).
        """
        logger.info(f"Running Retrieval Evaluation on {len(samples)} samples (K={k})")
        recall_scores, precision_scores, mrr_scores = [], [], []

        for s in samples:
            retrieved = s.get("retrieved_ids", [])[:k]
            relevant = set(s.get("relevant_ids", []))

            hits = [1 if r in relevant else 0 for r in retrieved]
            recall = sum(hits) / len(relevant) if relevant else 0.0
            precision = sum(hits) / k if k else 0.0
            mrr = next((1.0 / (i + 1) for i, h in enumerate(hits) if h), 0.0)

            recall_scores.append(recall)
            precision_scores.append(precision)
            mrr_scores.append(mrr)

        metrics = {
            f"Recall@{k}": round(sum(recall_scores) / len(recall_scores), 4),
            f"Precision@{k}": round(sum(precision_scores) / len(precision_scores), 4),
            "MRR": round(sum(mrr_scores) / len(mrr_scores), 4),
        }
        logger.info(f"Retrieval Metrics: {metrics}")
        return metrics

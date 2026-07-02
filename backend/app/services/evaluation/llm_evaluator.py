from typing import List, Dict, Any
from backend.app.core.logger import logger

class LLMEvaluator:
    """
    Module 3: Evaluates LLM output quality for faithfulness, relevance, and hallucination.
    Why it exists: Without measuring answer quality, we cannot trust educational content generation.
    Responsibilities: Compute ROUGE-L overlap, exact match, and hallucination rate from QA samples.
    How it connects: Calls Phase 7 LLM answer against benchmark ground truths.
    Future: Integrate Ragas or DeepEval for production-grade LLM evaluation pipelines.
    """

    @staticmethod
    def _rouge_l(hypothesis: str, reference: str) -> float:
        """Simple word-level ROUGE-L (LCS ratio) without external dependencies."""
        h_words = hypothesis.lower().split()
        r_words = reference.lower().split()
        if not h_words or not r_words:
            return 0.0
        # Length of LCS using DP
        m, n = len(h_words), len(r_words)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                dp[i][j] = dp[i-1][j-1] + 1 if h_words[i-1] == r_words[j-1] else max(dp[i-1][j], dp[i][j-1])
        lcs = dp[m][n]
        precision = lcs / m
        recall = lcs / n
        if precision + recall == 0:
            return 0.0
        return round(2 * precision * recall / (precision + recall), 4)

    @classmethod
    def evaluate(cls, samples: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        Evaluates each QA sample comparing 'answer' vs 'ground_truth'.
        Returns average ROUGE-L, exact match rate, and hallucination proxy.
        """
        logger.info(f"Running LLM Evaluation on {len(samples)} samples")
        rouge_scores, exact_matches = [], []

        for s in samples:
            answer = s.get("answer", "").strip().lower()
            truth = s.get("ground_truth", "").strip().lower()
            rouge_scores.append(cls._rouge_l(answer, truth))
            exact_matches.append(1.0 if answer == truth else 0.0)

        metrics = {
            "ROUGE_L": round(sum(rouge_scores) / len(rouge_scores), 4),
            "Exact_Match": round(sum(exact_matches) / len(exact_matches), 4),
            "Hallucination_Proxy": round(1.0 - sum(rouge_scores) / len(rouge_scores), 4),
        }
        logger.info(f"LLM Metrics: {metrics}")
        return metrics

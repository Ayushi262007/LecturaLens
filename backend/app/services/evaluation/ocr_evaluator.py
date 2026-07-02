from typing import List, Dict, Any
from backend.app.core.logger import logger

class OCREvaluator:
    """
    Module 4: Evaluates OCR accuracy using Character Error Rate (CER) and Word Error Rate (WER).
    Why it exists: OCR quality directly controls the accuracy of RAG context from slides.
    Responsibilities: Compare OCR predictions against ground truth slide text.
    How it connects: Evaluates the OCR Service from Phase 4.
    """

    @staticmethod
    def _edit_distance(a: str, b: str) -> int:
        dp = list(range(len(b) + 1))
        for i, ca in enumerate(a):
            new_dp = [i + 1]
            for j, cb in enumerate(b):
                new_dp.append(min(new_dp[-1] + 1, dp[j + 1] + 1, dp[j] + (ca != cb)))
            dp = new_dp
        return dp[-1]

    @classmethod
    def evaluate(cls, samples: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        Each sample must have 'prediction' and 'ground_truth' text strings.
        Returns average CER and WER.
        """
        logger.info(f"Running OCR Evaluation on {len(samples)} samples")
        cer_scores, wer_scores = [], []

        for s in samples:
            pred = s.get("prediction", "")
            truth = s.get("ground_truth", "")

            cer = cls._edit_distance(pred, truth) / max(len(truth), 1)
            pred_words = pred.split()
            truth_words = truth.split()
            wer = cls._edit_distance(pred_words, truth_words) / max(len(truth_words), 1)

            cer_scores.append(min(cer, 1.0))
            wer_scores.append(min(wer, 1.0))

        metrics = {
            "CER": round(sum(cer_scores) / len(cer_scores), 4),
            "WER": round(sum(wer_scores) / len(wer_scores), 4),
        }
        logger.info(f"OCR Metrics: {metrics}")
        return metrics

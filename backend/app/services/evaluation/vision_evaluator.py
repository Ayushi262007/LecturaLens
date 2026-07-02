from typing import List, Dict, Any
from backend.app.core.logger import logger

class VisionEvaluator:
    """
    Module 6: Evaluates image classification and captioning quality.
    Why it exists: Frame quality, scene detection, and slide classification are critical for Phase 4 accuracy.
    Responsibilities: Compute caption ROUGE-L and scene classification accuracy.
    How it connects: Evaluates Phase 4 outputs (BLIP captions, slide detection).
    """

    @staticmethod
    def _rouge_l_simple(hyp: str, ref: str) -> float:
        h, r = hyp.lower().split(), ref.lower().split()
        if not h or not r:
            return 0.0
        m, n = len(h), len(r)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                dp[i][j] = dp[i-1][j-1] + 1 if h[i-1] == r[j-1] else max(dp[i-1][j], dp[i][j-1])
        lcs = dp[m][n]
        p, r_score = lcs / m, lcs / n
        return round(2 * p * r_score / (p + r_score), 4) if (p + r_score) > 0 else 0.0

    @classmethod
    def evaluate(cls, samples: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        Each sample must have 'caption' and 'ground_truth_caption', and optionally 'scene_pred' and 'scene_label'.
        """
        logger.info(f"Running Vision Evaluation on {len(samples)} samples")
        caption_scores = [cls._rouge_l_simple(s.get("caption", ""), s.get("ground_truth_caption", "")) for s in samples]
        scene_hits = [1 if s.get("scene_pred") == s.get("scene_label") else 0 for s in samples if "scene_label" in s]

        metrics = {
            "Caption_ROUGE_L": round(sum(caption_scores) / len(caption_scores), 4),
            "Scene_Accuracy": round(sum(scene_hits) / len(scene_hits), 4) if scene_hits else 0.0,
        }
        logger.info(f"Vision Metrics: {metrics}")
        return metrics

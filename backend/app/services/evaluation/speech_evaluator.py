from typing import List, Dict, Any
from backend.app.core.logger import logger

class SpeechEvaluator:
    """
    Module 5: Evaluates speech recognition accuracy using Word Error Rate (WER).
    Why it exists: Transcript quality from Phase 3 is the foundation for all downstream NLP.
    Responsibilities: Compute WER comparing ASR output vs. manually verified transcripts.
    How it connects: Evaluates Faster-Whisper outputs from Phase 3.
    """

    @staticmethod
    def _wer(hypothesis: str, reference: str) -> float:
        h = hypothesis.lower().split()
        r = reference.lower().split()
        if not r:
            return 0.0
        dp = list(range(len(r) + 1))
        for i in range(1, len(h) + 1):
            new_dp = [i]
            for j in range(1, len(r) + 1):
                new_dp.append(min(new_dp[-1] + 1, dp[j] + 1, dp[j-1] + (h[i-1] != r[j-1])))
            dp = new_dp
        return round(dp[len(r)] / len(r), 4)

    @classmethod
    def evaluate(cls, samples: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        Each sample must have 'transcription' and 'ground_truth' strings.
        """
        logger.info(f"Running Speech Evaluation on {len(samples)} samples")
        wer_scores = [cls._wer(s.get("transcription", ""), s.get("ground_truth", "")) for s in samples]
        metrics = {
            "WER": round(sum(wer_scores) / len(wer_scores), 4),
            "Accuracy": round(1.0 - sum(wer_scores) / len(wer_scores), 4),
        }
        logger.info(f"Speech Metrics: {metrics}")
        return metrics

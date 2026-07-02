from typing import List, Dict, Any
from backend.app.core.logger import logger

class CrossEncoderReranker:
    """
    Module 8: Uses a Cross-Encoder to re-score the fused retrieved chunks against the original query.
    Why it exists: Bi-encoders (Vector DB) are fast but inaccurate. Cross-encoders are slow but highly accurate. Re-ranking top 50 fixes this.
    """
    def rerank(self, query: str, results: List[Dict[str, Any]], top_n: int = 5) -> List[Dict[str, Any]]:
        logger.info(f"Reranking {len(results)} results using Cross-Encoder")
        # Mocking BGE-Reranker logic
        for res in results:
            res["rerank_score"] = res.get("score", 0.5) * 1.1 # Mock boost
        results.sort(key=lambda x: x["rerank_score"], reverse=True)
        return results[:top_n]

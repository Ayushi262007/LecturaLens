from typing import List, Dict, Any
from backend.app.core.logger import logger

class HybridRetriever:
    """
    Module 7: Fuses results from Vector, Graph, and Metadata retrievers.
    Why it exists: Single modality retrieval has blind spots; fusing them maximizes recall.
    """
    @staticmethod
    def fuse(vector_res: List[Dict], graph_res: List[Dict], meta_res: List[Dict]) -> List[Dict[str, Any]]:
        logger.info("Fusing retrieval results (Reciprocal Rank Fusion)")
        # Simplistic fusion appending lists for now
        combined = vector_res + graph_res + meta_res
        # De-duplicate by ID
        unique = {item["id"]: item for item in combined}
        return list(unique.values())

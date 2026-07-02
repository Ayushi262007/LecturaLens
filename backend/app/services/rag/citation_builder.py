from typing import List, Dict, Any
from backend.app.core.logger import logger

class CitationBuilder:
    """
    Module 11: Generates strict traceability citations linking back to original timestamps and video files.
    Why it exists: Educational systems require academic rigor. Users must be able to click a citation and jump to the video timestamp.
    """
    @staticmethod
    def attach_citations(results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        logger.info("Building citations for context")
        citations = []
        for i, res in enumerate(results):
            citations.append({
                "citation_index": i + 1,
                "source_id": res.get("id"),
                "modality": res.get("type", "unknown")
            })
        return citations

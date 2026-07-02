from typing import List, Dict, Any
from backend.app.core.logger import logger

class ContextBuilder:
    """
    Module 9: Assembles the top N reranked chunks into a structured prompt package.
    Why it exists: LLMs need a highly structured schema (Context + Citations) to generate hallucination-free answers.
    """
    @staticmethod
    def build(results: List[Dict[str, Any]]) -> str:
        logger.info("Building context payload")
        context_str = "--- RETRIEVED CONTEXT ---\n"
        for i, res in enumerate(results):
            context_str += f"[{i+1}] {res.get('text', '')}\n"
        return context_str

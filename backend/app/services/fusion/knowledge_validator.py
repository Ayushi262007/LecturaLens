from typing import List, Dict, Any
from backend.app.core.logger import logger
from backend.app.core.exceptions import VideoProcessingError

class KnowledgeValidator:
    """
    Service responsible for scrubbing and validating the fused multimodal context before it is embedded and saved.
    Why it exists: If hallucinated OCR text or broken relationships enter the Knowledge Graph, the RAG system will confidently output incorrect answers (GIGO: Garbage In, Garbage Out).
    Responsibilities: Detect contradictory states, prune low-confidence relationships, and flag blocks that require human review.
    How it connects: Follows the Context Builder. Acts as the final quality-assurance gate before vectorization.
    Future AI Modules: Could integrate a lightweight LLM (like Llama-3-8B) to perform logical contradiction checks.
    """

    @staticmethod
    def validate_knowledge(fused_blocks: List[Dict[str, Any]], relationships: List[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Runs heuristics to identify and clean "garbage" data from the blocks.
        """
        logger.info("Starting Knowledge Validation.")
        
        valid_blocks = []
        dropped_count = 0
        flagged_count = 0
        
        for block in fused_blocks:
            # 1. Prune completely empty blocks
            text = block.get("text", "").strip()
            visuals = block.get("visual_context", [])
            
            if (not text or text == "[SILENCE]") and not visuals:
                dropped_count += 1
                continue
                
            # 2. Check for OCR Hallucinations (e.g., massive strings of gibberish without spaces)
            # If a visual scene has an OCR string > 50 chars with no spaces, it's likely a barcode or glitch.
            for scene in visuals:
                ocr_text = scene.get("ocr_text", "")
                if len(ocr_text) > 50 and " " not in ocr_text:
                    logger.debug(f"Pruning likely OCR hallucination at {block.get('start_time')}s")
                    scene["ocr_text"] = ""
                    block["is_flagged_for_review"] = True
                    flagged_count += 1
                    
            # 3. Clean low-confidence relationships
            # We filter out relationships that fall below our 0.6 strict confidence threshold
            rels = block.get("relationships", [])
            if rels:
                high_conf_rels = [r for r in rels if r.get("confidence", 1.0) >= 0.6]
                if len(high_conf_rels) != len(rels):
                    logger.debug(f"Pruned {len(rels) - len(high_conf_rels)} low-confidence relationships.")
                block["relationships"] = high_conf_rels
                
            # 4. Context Density Check
            # If the dense context string is suspiciously short (< 15 chars) and has no visual data, it might be a mic pop.
            dense_string = block.get("dense_context_string", "")
            if len(dense_string) < 15 and not visuals and not block.get("entities"):
                dropped_count += 1
                continue
                
            # Valid block, keep it
            valid_blocks.append(block)

        logger.info(f"Knowledge Validation complete. Dropped: {dropped_count}, Flagged: {flagged_count}, Retained: {len(valid_blocks)}")
        return valid_blocks

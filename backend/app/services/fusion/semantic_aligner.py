import numpy as np
from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer, util
from backend.app.core.logger import logger
from backend.app.core.exceptions import VideoProcessingError

class SemanticAligner:
    """
    Service responsible for semantically aligning spoken text with visually detected text (OCR).
    Why it exists: Whisper might mishear domain-specific terms (e.g., "PyTorch" as "pie torch"), while OCR on the slides might capture the exact spelling. Semantic alignment uses vector similarity to detect high overlap and cross-correct or enrich context.
    Responsibilities: Compute cosine similarity between spoken text and OCR text within the same temporal block.
    How it connects: Follows the Temporal Aligner.
    Future AI Modules: Reduces hallucinations in RAG by boosting the confidence of terms that appear in both audio and video.
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initializes the sentence transformer model.
        Using a lightweight model by default to ensure extremely fast CPU/GPU inference.
        """
        logger.info(f"Loading Semantic Aligner model: {model_name}")
        try:
            self.model = SentenceTransformer(model_name)
        except Exception as e:
            logger.error(f"Failed to load SentenceTransformer {model_name}: {e}")
            raise VideoProcessingError(f"Could not initialize Semantic Aligner: {e}")

    def align_semantics(self, fused_blocks: List[Dict[str, Any]], similarity_threshold: float = 0.5) -> List[Dict[str, Any]]:
        """
        Iterates over temporally fused blocks and calculates semantic similarity
        between the spoken text and the OCR text of the visual context.
        """
        logger.info("Starting semantic alignment of fused blocks.")
        
        for block in fused_blocks:
            spoken_text = block.get("text", "").strip()
            
            # If there's no speech (e.g., [SILENCE]), skip semantic alignment
            if not spoken_text or spoken_text == "[SILENCE]":
                block["semantic_overlap_score"] = 0.0
                continue
                
            visual_contexts = block.get("visual_context", [])
            ocr_texts = []
            
            # Aggregate all OCR text detected during this speech block
            for scene in visual_contexts:
                ocr = scene.get("ocr_text", "")
                if ocr:
                    ocr_texts.append(ocr)
                    
            combined_ocr = " ".join(ocr_texts).strip()
            
            # If there's no OCR text to compare against, score is 0
            if not combined_ocr:
                block["semantic_overlap_score"] = 0.0
                continue
                
            # Calculate Cosine Similarity
            try:
                # Encode text to embeddings
                spoken_embedding = self.model.encode(spoken_text, convert_to_tensor=True)
                ocr_embedding = self.model.encode(combined_ocr, convert_to_tensor=True)
                
                # Compute PyTorch cosine similarity and convert to float
                cosine_score = util.cos_sim(spoken_embedding, ocr_embedding).item()
                
                block["semantic_overlap_score"] = round(cosine_score, 4)
                
                # If similarity is high, we flag this block as "Highly Grounded"
                block["is_highly_grounded"] = cosine_score >= similarity_threshold
                
                if block["is_highly_grounded"]:
                    logger.debug(f"High semantic overlap ({cosine_score:.2f}) found between speech and OCR at {block['start_time']}s")
                    
            except Exception as e:
                logger.error(f"Error during semantic similarity computation: {e}")
                block["semantic_overlap_score"] = 0.0
                block["is_highly_grounded"] = False

        logger.info("Semantic alignment complete.")
        return fused_blocks

import numpy as np
from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer
from backend.app.core.logger import logger
from backend.app.core.exceptions import VideoProcessingError

class MultimodalEmbeddingFusion:
    """
    Service responsible for transforming the dense, fused textual context into high-dimensional vector embeddings.
    Why it exists: Vector databases (like Qdrant or FAISS) cannot search raw text efficiently. They require mathematical vectors to perform cosine similarity searches (Semantic Search) for RAG.
    Responsibilities: Embed the 'dense_context_string' using a neural transformer model.
    How it connects: Follows Knowledge Validation and prepares the exact payload required for Knowledge Storage (Module 11).
    Future AI Modules: Could be upgraded to cross-attention models where the actual image tensor is embedded alongside the text using CLIP/SigLIP.
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initializes the embedding model.
        Using the same model family as the Semantic Aligner ensures consistent vector space representation.
        """
        logger.info(f"Loading Embedding Fusion model: {model_name}")
        try:
            self.model = SentenceTransformer(model_name)
            # Fetch the embedding dimension (e.g., 384 for all-MiniLM-L6-v2) to validate the DB schema later.
            self.embedding_dimension = self.model.get_sentence_embedding_dimension()
            logger.info(f"Model loaded. Vector dimension: {self.embedding_dimension}")
        except Exception as e:
            logger.error(f"Failed to load Embedding model {model_name}: {e}")
            raise VideoProcessingError(f"Embedding Fusion initialization failed: {e}")

    def generate_embeddings(self, valid_blocks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Calculates the vector embeddings for every valid block and attaches it as a list of floats.
        """
        logger.info(f"Starting Multimodal Embedding Generation for {len(valid_blocks)} blocks.")
        
        if not valid_blocks:
            logger.warning("No valid blocks provided for embedding generation.")
            return []

        try:
            # We extract all strings into a single list to leverage PyTorch's highly optimized batch processing.
            # Passing 100 sentences at once is exponentially faster than passing 1 sentence 100 times.
            context_strings = [block.get("dense_context_string", "") for block in valid_blocks]
            
            # Generate embeddings (returns a NumPy array of shape [num_blocks, embedding_dimension])
            # convert_to_numpy=True ensures we don't accidentally leak PyTorch tensor memory
            embeddings = self.model.encode(context_strings, convert_to_numpy=True, show_progress_bar=False)
            
            # Map the embeddings back to their respective dictionaries
            for i, block in enumerate(valid_blocks):
                # We convert the numpy array to a standard Python list of floats.
                # JSON cannot natively serialize NumPy arrays, and Postgres pgvector expects a standard list.
                block["embedding_vector"] = embeddings[i].tolist()
                
            logger.info("Embedding generation complete.")
            return valid_blocks
            
        except Exception as e:
            logger.error(f"Failed to generate embeddings: {e}")
            raise VideoProcessingError(f"Embedding Generation failed: {e}")

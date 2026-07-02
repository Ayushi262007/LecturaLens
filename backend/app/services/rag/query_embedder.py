from sentence_transformers import SentenceTransformer
from backend.app.core.logger import logger

class QueryEmbedder:
    """
    Module 3: Converts the processed text query into a vector.
    Why it exists: Needed to perform cosine similarity against the embedded document chunks.
    """
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        logger.info(f"Loading RAG Query Embedder: {model_name}")
        self.model = SentenceTransformer(model_name)
        
    def embed(self, query: str) -> list:
        logger.info("Embedding query")
        return self.model.encode(query, convert_to_numpy=True).tolist()

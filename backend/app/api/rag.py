import time
from fastapi import APIRouter, status
from pydantic import BaseModel
from typing import List, Dict, Any

from backend.app.core.logger import logger
from backend.app.services.rag.query_processor import QueryProcessor
from backend.app.services.rag.intent_classifier import IntentClassifier
from backend.app.services.rag.query_embedder import QueryEmbedder
from backend.app.services.rag.vector_retriever import VectorRetriever
from backend.app.services.rag.graph_retriever import GraphRetriever
from backend.app.services.rag.metadata_retriever import MetadataRetriever
from backend.app.services.rag.hybrid_retriever import HybridRetriever
from backend.app.services.rag.reranker import CrossEncoderReranker
from backend.app.services.rag.context_builder import ContextBuilder
from backend.app.services.rag.context_compressor import ContextCompressor
from backend.app.services.rag.citation_builder import CitationBuilder
from backend.app.services.rag.evaluator import RetrievalEvaluator

router = APIRouter()

class RAGQuery(BaseModel):
    query: str
    video_id: str = None
    
# Initialize models at startup
_embedder = QueryEmbedder()
_reranker = CrossEncoderReranker()
_vec_retriever = VectorRetriever()
_graph_retriever = GraphRetriever()
_meta_retriever = MetadataRetriever()

@router.post("/retrieve", status_code=status.HTTP_200_OK)
def hybrid_retrieve(req: RAGQuery):
    """
    Module 13: RAG API Endpoint. Orchestrates Phase 6.
    """
    start_time = time.time()
    
    # 1. Process & Classify
    clean_q = QueryProcessor.process(req.query)
    intent = IntentClassifier.classify(clean_q)
    
    # 2. Embed
    q_vec = _embedder.embed(clean_q)
    
    # 3. Retrieve (Parallelizable in production)
    vec_res = _vec_retriever.retrieve(q_vec)
    graph_res = _graph_retriever.retrieve(clean_q)
    meta_res = _meta_retriever.retrieve(clean_q)
    
    # 4. Hybrid Fuse
    fused = HybridRetriever.fuse(vec_res, graph_res, meta_res)
    
    # 5. Rerank
    reranked = _reranker.rerank(clean_q, fused)
    
    # 6. Build Context & Citations
    raw_context = ContextBuilder.build(reranked)
    compressed_context = ContextCompressor.compress(raw_context)
    citations = CitationBuilder.attach_citations(reranked)
    
    # 7. Evaluate
    latency = round((time.time() - start_time) * 1000, 2)
    RetrievalEvaluator.log_metrics(reranked, latency)
    
    return {
        "query": clean_q,
        "intent": intent,
        "latency_ms": latency,
        "compressed_context": compressed_context,
        "citations": citations
    }

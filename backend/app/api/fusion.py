from fastapi import APIRouter, HTTPException, BackgroundTasks, status
from pydantic import BaseModel
from pathlib import Path

from backend.app.core.logger import logger
from backend.app.core.config import settings
from backend.app.core.exceptions import VideoProcessingError

# Import Phase 5 Services
from backend.app.services.fusion.knowledge_loader import KnowledgeLoader
from backend.app.services.fusion.temporal_aligner import TemporalAligner
from backend.app.services.fusion.semantic_aligner import SemanticAligner
from backend.app.services.fusion.entity_extractor import EntityExtractor
from backend.app.services.fusion.entity_linker import EntityLinker
from backend.app.services.fusion.relationship_extractor import RelationshipExtractor
from backend.app.services.fusion.graph_builder import KnowledgeGraphBuilder
from backend.app.services.fusion.context_builder import ContextBuilder
from backend.app.services.fusion.knowledge_validator import KnowledgeValidator
from backend.app.services.fusion.embedding_fusion import MultimodalEmbeddingFusion
from backend.app.services.fusion.knowledge_storage import KnowledgeStorage

router = APIRouter()

class FusionRequest(BaseModel):
    upload_id: str

def execute_fusion_pipeline(upload_id: str):
    """
    Synchronous orchestrator for the Phase 5 Multimodal Knowledge Fusion Engine.
    Executes all 11 modules sequentially.
    """
    logger.info(f"--- STARTING MULTIMODAL FUSION PIPELINE FOR {upload_id} ---")
    try:
        # Module 1: Load fragmented data
        context = KnowledgeLoader.load_multimodal_context(upload_id, settings.METADATA_DIR)
        
        # Module 2: Temporal Alignment
        fused_blocks = TemporalAligner.align_modalities(context.get("speech", {}), context.get("vision", {}))
        
        # Module 3: Semantic Alignment
        semantic_aligner = SemanticAligner()
        fused_blocks = semantic_aligner.align_semantics(fused_blocks)
        
        # Module 4: Entity Extraction
        entity_extractor = EntityExtractor()
        fused_blocks = entity_extractor.extract_entities(fused_blocks)
        
        # Module 5: Entity Linking
        linker = EntityLinker()
        fused_blocks = linker.link_entities(fused_blocks)
        
        # Module 6: Relationship Extraction
        rel_extractor = RelationshipExtractor()
        fused_blocks = rel_extractor.extract_relationships(fused_blocks)
        
        # Module 7: Graph Construction
        graph_builder = KnowledgeGraphBuilder()
        graph = graph_builder.build_graph(fused_blocks, upload_id)
        serialized_graph = graph_builder.serialize_graph()
        
        # Module 8: Context Building
        fused_blocks = ContextBuilder.build_dense_context(fused_blocks)
        
        # Module 9: Knowledge Validation
        validated_blocks = KnowledgeValidator.validate_knowledge(fused_blocks)
        
        # Module 10: Embedding Generation
        embedder = MultimodalEmbeddingFusion()
        vector_blocks = embedder.generate_embeddings(validated_blocks)
        
        # Module 11: Storage
        KnowledgeStorage.save_fused_knowledge(upload_id, serialized_graph, vector_blocks)
        
        logger.info(f"--- FUSION PIPELINE COMPLETED SUCCESSFULLY FOR {upload_id} ---")
        
    except Exception as e:
        logger.error(f"FUSION PIPELINE FAILED for {upload_id}: {e}", exc_info=True)
        # In a real system, you would update the DB status to 'FAILED' here.


@router.post("/fuse", status_code=status.HTTP_202_ACCEPTED)
async def trigger_fusion(request: FusionRequest, background_tasks: BackgroundTasks):
    """
    API Endpoint to trigger the multimodal fusion pipeline.
    Why it exists: Decouples the heavy processing from the initial video upload. Allows clients to trigger graph generation on demand.
    """
    logger.info(f"Received API request to trigger Fusion for upload_id: {request.upload_id}")
    
    # We dispatch the heavy NLP/Embedding work to a background task so the API responds instantly.
    background_tasks.add_task(execute_fusion_pipeline, request.upload_id)
    
    return {
        "upload_id": request.upload_id,
        "status": "Fusion pipeline initiated in background.",
        "message": "Knowledge Graph construction and vectorization has started."
    }

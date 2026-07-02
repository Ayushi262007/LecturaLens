import json
from pathlib import Path
from typing import List, Dict, Any
from backend.app.core.config import settings
from backend.app.core.logger import logger
from backend.app.core.exceptions import VideoProcessingError

class KnowledgeStorage:
    """
    Service responsible for persisting the fused knowledge structures to disk/database.
    Why it exists: After spending GPU compute generating graphs and vectors, we must securely save the state so the RAG pipeline (Phase 6) can query it instantly without reprocessing the video.
    Responsibilities: Serialize the NetworkX Knowledge Graph and the Vector-enriched blocks to a unified JSON structure (simulating DB insertion).
    How it connects: Final processing step of Phase 5.
    Future AI Modules: In Phase 6, this logic will directly execute INSERT statements into PostgreSQL (pgvector) and Neo4j via SQLAlchemy and the Neo4j Python Driver.
    """

    @staticmethod
    def save_fused_knowledge(upload_id: str, graph_data: Dict[str, Any], vector_blocks: List[Dict[str, Any]]) -> Path:
        """
        Aggregates the structural graph and the semantic vector blocks into a single payload and saves it.
        """
        logger.info(f"Initiating knowledge persistence for {upload_id}")
        
        try:
            # Construct the final unified schema
            knowledge_payload = {
                "upload_id": upload_id,
                "version": "1.0",
                "knowledge_graph": graph_data,
                "vector_blocks": vector_blocks
            }
            
            # Ensure the output directory exists
            output_dir = settings.PROCESSED_DIR / "knowledge"
            output_dir.mkdir(parents=True, exist_ok=True)
            
            output_file = output_dir / f"{upload_id}_fused_knowledge.json"
            
            # Write to disk. We use ensure_ascii=False to properly support international characters.
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(knowledge_payload, f, indent=4, ensure_ascii=False)
                
            logger.info(f"Successfully persisted multimodal knowledge to {output_file}")
            
            # Mock DB Insertion for future expansion
            KnowledgeStorage._mock_database_insertion(knowledge_payload)
            
            return output_file
            
        except IOError as e:
            logger.error(f"File system error while saving knowledge for {upload_id}: {e}")
            raise VideoProcessingError(f"Failed to write knowledge payload to disk: {e}")
        except Exception as e:
            logger.error(f"Unexpected error in Knowledge Storage: {e}")
            raise VideoProcessingError(f"Knowledge persistence failed: {e}")

    @staticmethod
    def _mock_database_insertion(payload: Dict[str, Any]):
        """
        Placeholder method illustrating where actual database ORM calls will reside.
        """
        logger.debug("Simulating PostgreSQL/Neo4j database transaction...")
        node_count = len(payload["knowledge_graph"].get("nodes", []))
        vector_count = len(payload.get("vector_blocks", []))
        logger.debug(f"Transaction Complete: Inserted {node_count} nodes and {vector_count} vector records.")

from typing import List, Dict, Any
import re
from backend.app.core.logger import logger

class EntityLinker:
    """
    Service responsible for normalizing and resolving entities to a canonical form.
    Why it exists: If the graph has separate nodes for "NN", "Neural Net", and "Neural Network", graph traversal and RAG retrieval will fail to connect related concepts.
    Responsibilities: Deduplicate, normalize casing/punctuation, and map aliases to a single canonical entity representation.
    How it connects: Follows Entity Extraction and prepares normalized nodes for Relationship Extraction.
    Future AI Modules: Could be integrated with Wikidata/DBpedia APIs for rigorous real-world entity grounding.
    """

    def __init__(self):
        # In a production system, this could be loaded from a database or a domain-specific ontology file.
        # Here we define a simple, extensible alias mapping for educational/AI concepts.
        self.alias_map = {
            "nn": "Neural Network",
            "neural net": "Neural Network",
            "cnn": "Convolutional Neural Network",
            "rnn": "Recurrent Neural Network",
            "ml": "Machine Learning",
            "ai": "Artificial Intelligence",
            "rl": "Reinforcement Learning",
            "nlp": "Natural Language Processing",
            "gpu": "Graphics Processing Unit",
            "llm": "Large Language Model"
        }

    def link_entities(self, fused_blocks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Iterates over entities in the fused blocks, normalizes them, and assigns a canonical ID.
        """
        logger.info("Starting Entity Linking and Normalization.")
        
        for block in fused_blocks:
            entities = block.get("entities", [])
            
            # Use a dictionary to naturally deduplicate within the same block after normalization
            normalized_entities_dict = {}
            
            for ent in entities:
                raw_text = ent.get("text", "")
                
                # 1. Normalize casing and strip excessive whitespace/punctuation
                clean_text = self._normalize_string(raw_text)
                
                # 2. Skip empty entities or single character glitches
                if len(clean_text) < 2 and not clean_text.isalnum():
                    continue
                    
                # 3. Resolve aliases (Entity Linking)
                canonical_name = self._resolve_alias(clean_text)
                
                # Create a deterministic ID based on the canonical name for the Graph DB
                canonical_id = canonical_name.upper().replace(" ", "_")
                
                # If we've already added this canonical entity in this block, we can skip it
                if canonical_id not in normalized_entities_dict:
                    normalized_entities_dict[canonical_id] = {
                        "id": canonical_id,
                        "canonical_name": canonical_name,
                        "original_text": raw_text,
                        "label": ent.get("label", "UNKNOWN")
                    }
                    
            # Replace the raw entities with the linked/normalized entities
            block["linked_entities"] = list(normalized_entities_dict.values())
            
            if block["linked_entities"]:
                logger.debug(f"Linked {len(block['linked_entities'])} canonical entities at {block.get('start_time')}s")
                
        logger.info("Entity linking complete.")
        return fused_blocks

    def _normalize_string(self, text: str) -> str:
        """
        Removes special characters and normalizes spaces.
        E.g., "  Neural-Net  " -> "neural net"
        """
        # Convert to lowercase
        text = text.lower()
        # Replace hyphens and underscores with spaces
        text = re.sub(r"[-_]", " ", text)
        # Remove anything that isn't alphanumeric or a space
        text = re.sub(r"[^a-z0-9\s]", "", text)
        # Collapse multiple spaces
        text = re.sub(r"\s+", " ", text).strip()
        return text

    def _resolve_alias(self, clean_text: str) -> str:
        """
        Checks the alias map for the canonical term. Returns Title Cased canonical name.
        """
        if clean_text in self.alias_map:
            return self.alias_map[clean_text]
        # If no alias, just return Title Case of the cleaned text
        return clean_text.title()

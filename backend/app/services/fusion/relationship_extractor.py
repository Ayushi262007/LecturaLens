import spacy
from typing import List, Dict, Any
from backend.app.core.logger import logger
from backend.app.core.exceptions import VideoProcessingError

class RelationshipExtractor:
    """
    Service responsible for extracting semantic relationships (edges) between linked entities (nodes).
    Why it exists: A Knowledge Graph is defined by its edges. Knowing "Geoffrey Hinton" and "Neural Network" are in the same sentence is weak; knowing "Geoffrey Hinton [INVENTED] Neural Network" is a powerful semantic fact.
    Responsibilities: Use dependency parsing (spaCy) to identify Subject-Verb-Object (SVO) triples from transcript blocks.
    How it connects: Follows Entity Linking and outputs relationship metadata for the Graph Builder.
    Future AI Modules: Critical for Multi-hop Reasoning in RAG.
    """

    def __init__(self, spacy_model: str = "en_core_web_sm"):
        logger.info(f"Loading Relationship Extractor NLP model: {spacy_model}")
        try:
            self.nlp = spacy.load(spacy_model)
        except OSError:
            logger.error(f"spaCy model '{spacy_model}' not found.")
            raise VideoProcessingError(f"Missing NLP model dependency: {spacy_model}")
        except Exception as e:
            logger.error(f"Failed to initialize Relationship Extractor: {e}")
            raise VideoProcessingError(f"Relationship Extractor initialization failed: {e}")

    def extract_relationships(self, fused_blocks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extracts directional relationships between linked entities in the same block.
        """
        logger.info("Starting Semantic Relationship Extraction.")
        
        for block in fused_blocks:
            spoken_text = block.get("text", "").strip()
            linked_entities = block.get("linked_entities", [])
            relationships = []
            
            # We need at least 2 entities in the block to form a relationship
            if len(linked_entities) >= 2 and spoken_text and spoken_text != "[SILENCE]":
                try:
                    doc = self.nlp(spoken_text)
                    # A very basic SVO (Subject-Verb-Object) heuristic extraction
                    # In a production Deep Learning system, a dedicated RE model (like REBEL) would be used.
                    for token in doc:
                        # Find the main verbs
                        if token.pos_ == "VERB":
                            subjects = [w for w in token.lefts if w.dep_ in ("nsubj", "nsubjpass")]
                            objects = [w for w in token.rights if w.dep_ in ("dobj", "pobj", "attr")]
                            
                            if subjects and objects:
                                # Map the raw syntactic subject/object to our canonical linked entities
                                sub_ent = self._find_matching_entity(subjects[0].text, linked_entities)
                                obj_ent = self._find_matching_entity(objects[0].text, linked_entities)
                                
                                if sub_ent and obj_ent and sub_ent["id"] != obj_ent["id"]:
                                    relation = {
                                        "source_id": sub_ent["id"],
                                        "predicate": token.lemma_.upper(),
                                        "target_id": obj_ent["id"],
                                        "confidence": 0.8  # Heuristic baseline confidence
                                    }
                                    relationships.append(relation)
                except Exception as e:
                    logger.warning(f"Relationship extraction failed on block starting at {block.get('start_time')}: {e}")
                    
            # We also establish "CO_OCCURRENCE" relationships for entities found together on visual slides
            # where grammatical verbs might not exist (e.g., bullet points).
            if len(linked_entities) >= 2 and block.get("visual_context"):
                # Create a loose co-occurrence web
                for i in range(len(linked_entities)):
                    for j in range(i + 1, len(linked_entities)):
                        ent_a = linked_entities[i]
                        ent_b = linked_entities[j]
                        if "VISION" in ent_a.get("label", "") or "VISION" in ent_b.get("label", ""):
                            relation = {
                                "source_id": ent_a["id"],
                                "predicate": "CO_OCCURS_WITH",
                                "target_id": ent_b["id"],
                                "confidence": 0.5
                            }
                            # Ensure we don't duplicate relationships
                            if not any(r["source_id"] == relation["source_id"] and r["target_id"] == relation["target_id"] for r in relationships):
                                relationships.append(relation)

            block["relationships"] = relationships
            if relationships:
                logger.debug(f"Extracted {len(relationships)} relationships at {block.get('start_time')}s")

        logger.info("Relationship extraction complete.")
        return fused_blocks

    def _find_matching_entity(self, word: str, linked_entities: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Matches a raw grammatical token (e.g., "Hinton") to the established canonical entity.
        """
        for ent in linked_entities:
            # We check if the token is a substring of the original entity text.
            if word.lower() in ent["original_text"].lower():
                return ent
        return None

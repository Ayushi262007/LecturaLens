import spacy
from typing import List, Dict, Any
from backend.app.core.logger import logger
from backend.app.core.exceptions import VideoProcessingError

class EntityExtractor:
    """
    Service responsible for extracting Named Entities from fused multimodal text.
    Why it exists: To build a Knowledge Graph, we need discrete 'Nodes' (Entities). Raw text is useless for Graph construction.
    Responsibilities: Use NLP models to extract structured entities (Algorithms, Persons, Organizations, Dates) from transcript blocks.
    How it connects: Processes the output from Semantic Alignment.
    Future AI Modules: Entities act as the primary lookup keys for Knowledge Graph queries in the RAG pipeline.
    """

    def __init__(self, spacy_model: str = "en_core_web_sm"):
        """
        Initializes the NLP engine. 
        Defaults to a lightweight spaCy model for fast, CPU-bound inference.
        """
        logger.info(f"Loading Entity Extractor NLP model: {spacy_model}")
        try:
            # Note: In a production Docker environment, ensure `python -m spacy download en_core_web_sm` is run.
            self.nlp = spacy.load(spacy_model)
        except OSError:
            logger.error(f"spaCy model '{spacy_model}' not found. Please install it.")
            raise VideoProcessingError(f"Missing NLP model dependency: {spacy_model}")
        except Exception as e:
            logger.error(f"Failed to initialize Entity Extractor: {e}")
            raise VideoProcessingError(f"Entity Extractor initialization failed: {e}")

    def extract_entities(self, fused_blocks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Parses text inside the fused blocks and extracts named entities.
        Appends a list of extracted entity dictionaries to each block.
        """
        logger.info("Starting Named Entity Extraction (NER) on fused blocks.")
        
        for block in fused_blocks:
            spoken_text = block.get("text", "").strip()
            extracted_entities = []
            
            if spoken_text and spoken_text != "[SILENCE]":
                try:
                    # Process text through spaCy NLP pipeline
                    doc = self.nlp(spoken_text)
                    
                    for ent in doc.ents:
                        # Filter out overly common or irrelevant entity types if needed
                        # e.g., we might only care about PERSON, ORG, GPE, PRODUCT, EVENT, DATE
                        entity_data = {
                            "text": ent.text.strip(),
                            "label": ent.label_,
                            "start_char": ent.start_char,
                            "end_char": ent.end_char
                        }
                        extracted_entities.append(entity_data)
                except Exception as e:
                    logger.warning(f"NER failed on block starting at {block.get('start_time')}: {e}")
            
            # Also attempt to extract entities from highly grounded OCR text
            # This is critical if the professor doesn't say a word out loud, but it's on the slide.
            for scene in block.get("visual_context", []):
                ocr_text = scene.get("ocr_text", "").strip()
                if ocr_text:
                    try:
                        doc_ocr = self.nlp(ocr_text)
                        for ent in doc_ocr.ents:
                            entity_data = {
                                "text": ent.text.strip(),
                                "label": f"VISION_{ent.label_}", # Prefix to trace provenance
                                "start_char": None,
                                "end_char": None
                            }
                            # Avoid duplicates from speech and vision
                            if not any(e["text"].lower() == entity_data["text"].lower() for e in extracted_entities):
                                extracted_entities.append(entity_data)
                    except Exception as e:
                        logger.warning(f"Vision NER failed: {e}")

            block["entities"] = extracted_entities
            
            if extracted_entities:
                logger.debug(f"Extracted {len(extracted_entities)} entities at {block.get('start_time')}s")

        logger.info("Entity extraction complete.")
        return fused_blocks

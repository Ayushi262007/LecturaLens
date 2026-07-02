from backend.app.core.logger import logger

class IntentClassifier:
    """
    Module 2: Classifies the query intent to route to the correct retrieval strategy.
    Why it exists: A query like 'Who is Hinton?' is best for Graph DB, while 'What was the equation?' needs Visual/Vector search.
    """
    @staticmethod
    def classify(query: str) -> str:
        logger.info("Classifying query intent")
        # Heuristic-based for now. Production would use a small classifier model (e.g. SetFit).
        if any(word in query for who_word in ["who", "person", "author"]):
            return "ENTITY_CENTRIC"
        elif any(word in query for visual_word in ["equation", "diagram", "slide", "show"]):
            return "VISUAL_CENTRIC"
        return "GENERAL_SEMANTIC"

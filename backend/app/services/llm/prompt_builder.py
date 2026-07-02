from backend.app.core.logger import logger

class PromptBuilder:
    """
    Module 1: Constructs the system and user prompts for the LLM.
    Why it exists: Separates business logic from string manipulation.
    """
    @staticmethod
    def build(context: str, query: str, task_type: str = "qa") -> str:
        logger.info(f"Building prompt for task: {task_type}")
        base_prompt = (
            "You are an expert AI tutor. Answer the user's question strictly using the provided context.\n"
            "If the context does not contain the answer, reply 'I don't know'.\n\n"
            f"CONTEXT:\n{context}\n\n"
            f"USER QUERY: {query}"
        )
        return base_prompt

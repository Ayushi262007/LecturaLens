import re
from backend.app.core.logger import logger
from backend.app.core.exceptions import BaseAPIException

class QueryProcessor:
    """
    Module 1: Cleans and standardizes the user's raw query.
    Why it exists: Raw user input is often messy (typos, extra spaces, special chars).
    """
    @staticmethod
    def process(raw_query: str) -> str:
        if not raw_query or not raw_query.strip():
            raise BaseAPIException("Query cannot be empty", status_code=400)
        
        logger.info(f"Processing raw query: {raw_query}")
        clean = raw_query.lower().strip()
        clean = re.sub(r'\s+', ' ', clean)
        clean = re.sub(r'[^\w\s\?]', '', clean)
        return clean

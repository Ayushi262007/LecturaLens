import re
from fastapi import Request, HTTPException
from backend.app.core.logger import logger

class SecurityHardening:
    """
    Module 12: Security Hardening.
    Why it exists: AI systems are vulnerable to prompt injection, path traversal, and DoS attacks.
    """

    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """Prevents path traversal attacks in file uploads."""
        clean = re.sub(r'[^\w\-.]', '_', filename)
        clean = clean.lstrip('.')
        return clean

    @staticmethod
    def detect_prompt_injection(text: str) -> bool:
        """Detects common LLM prompt injection patterns."""
        patterns = [
            r"ignore\s+(previous|above|all)\s+(instructions|prompts)",
            r"you\s+are\s+now\s+a",
            r"disregard\s+everything",
            r"system\s*:\s*",
        ]
        for p in patterns:
            if re.search(p, text, re.IGNORECASE):
                logger.warning(f"Prompt injection detected: {text[:50]}...")
                return True
        return False

    @staticmethod
    def validate_upload_size(content_length: int, max_mb: int = 500) -> bool:
        max_bytes = max_mb * 1024 * 1024
        if content_length > max_bytes:
            raise HTTPException(status_code=413, detail=f"File exceeds {max_mb}MB limit")
        return True

import json
import hashlib
from typing import Any, Optional
from backend.app.core.logger import logger

class CacheLayer:
    """
    Module 6: In-memory caching layer.
    Why it exists: Embedding generation and LLM calls are expensive. Caching identical requests saves cost.
    Future: Replace with Redis for distributed, persistent caching.
    """
    _store: dict = {}

    @classmethod
    def _key(cls, namespace: str, identifier: str) -> str:
        return hashlib.sha256(f"{namespace}:{identifier}".encode()).hexdigest()

    @classmethod
    def get(cls, namespace: str, identifier: str) -> Optional[Any]:
        key = cls._key(namespace, identifier)
        if key in cls._store:
            logger.debug(f"Cache HIT: {namespace}/{identifier[:30]}")
            return cls._store[key]
        logger.debug(f"Cache MISS: {namespace}/{identifier[:30]}")
        return None

    @classmethod
    def set(cls, namespace: str, identifier: str, value: Any):
        key = cls._key(namespace, identifier)
        cls._store[key] = value

    @classmethod
    def clear(cls):
        cls._store.clear()
        logger.info("Cache cleared.")

    @classmethod
    def stats(cls) -> dict:
        return {"entries": len(cls._store)}

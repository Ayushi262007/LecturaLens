from typing import Dict, Any
from backend.app.core.logger import logger

class ModelServingLayer:
    """
    Module 5: Model Serving Layer.
    Why it exists: Decouples model lifecycle from business logic. Enables model hot-swapping.
    Future: Replace with NVIDIA Triton or TorchServe for GPU-optimized serving.
    """
    _registry: Dict[str, Any] = {}

    @classmethod
    def register(cls, model_name: str, model_instance: Any):
        cls._registry[model_name] = model_instance
        logger.info(f"Model registered: {model_name}")

    @classmethod
    def get_model(cls, model_name: str) -> Any:
        if model_name not in cls._registry:
            logger.warning(f"Model '{model_name}' not found in registry.")
            return None
        return cls._registry[model_name]

    @classmethod
    def list_models(cls) -> list:
        return list(cls._registry.keys())

import json
from pathlib import Path
from typing import List, Dict, Any
from backend.app.core.logger import logger
from backend.app.core.config import settings

BENCHMARKS_DIR = settings.PROCESSED_DIR / "benchmarks"

class BenchmarkDatasetManager:
    """
    Module 1: Manages benchmark datasets for reproducible evaluation.
    Why it exists: Without standardized datasets, evaluation results are not comparable across runs or research papers.
    Responsibilities: Create, load, and validate benchmark fixtures for retrieval, QA, OCR, and speech tasks.
    How it connects: All downstream evaluators (Modules 2-8) load their test data from this manager.
    Future: Replace with Hugging Face Datasets integration for access to SQuAD, TriviaQA, etc.
    """

    @staticmethod
    def _dir() -> Path:
        BENCHMARKS_DIR.mkdir(parents=True, exist_ok=True)
        return BENCHMARKS_DIR

    @classmethod
    def create_qa_benchmark(cls, name: str, samples: List[Dict[str, Any]]) -> Path:
        """Saves a list of QA samples as a named benchmark fixture."""
        path = cls._dir() / f"{name}.json"
        with open(path, "w") as f:
            json.dump({"name": name, "samples": samples}, f, indent=4)
        logger.info(f"Benchmark dataset '{name}' created with {len(samples)} samples at {path}")
        return path

    @classmethod
    def load_benchmark(cls, name: str) -> Dict[str, Any]:
        """Loads a benchmark fixture by name."""
        path = cls._dir() / f"{name}.json"
        if not path.exists():
            logger.warning(f"Benchmark '{name}' not found. Generating default stub.")
            return cls._default_stub(name)
        with open(path, "r") as f:
            return json.load(f)

    @staticmethod
    def _default_stub(name: str) -> Dict[str, Any]:
        """Returns a minimal stub dataset for smoke-testing the evaluation pipeline."""
        return {
            "name": name,
            "samples": [
                {"query": "What is backpropagation?", "ground_truth": "Backpropagation minimizes error.",
                 "retrieved_context": "Backpropagation is used to minimize error in neural networks.", "answer": "Backpropagation minimizes error."},
            ]
        }

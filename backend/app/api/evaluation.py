from fastapi import APIRouter, status
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

from backend.app.core.logger import logger
from backend.app.services.evaluation.benchmark_manager import BenchmarkDatasetManager
from backend.app.services.evaluation.retrieval_evaluator import RetrievalEvaluator
from backend.app.services.evaluation.llm_evaluator import LLMEvaluator
from backend.app.services.evaluation.multimodal_evaluator import MultimodalEvaluator
from backend.app.services.evaluation.experiment_tracker import ExperimentTracker
from backend.app.services.evaluation.visualizer import Visualizer
from backend.app.services.evaluation.report_generator import ResearchReportGenerator

router = APIRouter()


class BenchmarkCreateRequest(BaseModel):
    name: str
    samples: List[Dict[str, Any]]


class EvalRunRequest(BaseModel):
    benchmark_name: str
    config: Dict[str, Any] = {}


# --- Endpoints ---

@router.post("/eval/benchmark", status_code=status.HTTP_201_CREATED)
def create_benchmark(req: BenchmarkCreateRequest):
    """Create a named benchmark dataset for reproducible evaluation."""
    path = BenchmarkDatasetManager.create_qa_benchmark(req.name, req.samples)
    return {"benchmark": req.name, "samples": len(req.samples), "path": str(path)}


@router.get("/eval/benchmark/{name}")
def load_benchmark(name: str):
    """Load an existing benchmark dataset by name."""
    return BenchmarkDatasetManager.load_benchmark(name)


@router.post("/eval/run/llm")
def run_llm_eval(req: EvalRunRequest):
    """Run LLM evaluation on a named benchmark and log the experiment."""
    data = BenchmarkDatasetManager.load_benchmark(req.benchmark_name)
    metrics = LLMEvaluator.evaluate(data["samples"])
    ExperimentTracker.log_run(f"llm_{req.benchmark_name}", req.config, metrics)
    chart = Visualizer.generate_bar_chart_data("LLM Evaluation", metrics)
    Visualizer.save_chart_data(chart, f"llm_{req.benchmark_name}")
    ResearchReportGenerator.generate(f"llm_{req.benchmark_name}", req.config, metrics, [chart])
    return {"benchmark": req.benchmark_name, "metrics": metrics}


@router.post("/eval/run/retrieval")
def run_retrieval_eval(req: EvalRunRequest):
    """Run retrieval evaluation on a named benchmark and log the experiment."""
    data = BenchmarkDatasetManager.load_benchmark(req.benchmark_name)
    metrics = RetrievalEvaluator.evaluate(data["samples"])
    ExperimentTracker.log_run(f"retrieval_{req.benchmark_name}", req.config, metrics)
    chart = Visualizer.generate_bar_chart_data("Retrieval Evaluation", metrics)
    Visualizer.save_chart_data(chart, f"retrieval_{req.benchmark_name}")
    ResearchReportGenerator.generate(f"retrieval_{req.benchmark_name}", req.config, metrics, [chart])
    return {"benchmark": req.benchmark_name, "metrics": metrics}


@router.post("/eval/run/multimodal")
def run_multimodal_eval(req: EvalRunRequest):
    """Run full end-to-end multimodal evaluation."""
    data = BenchmarkDatasetManager.load_benchmark(req.benchmark_name)
    metrics = MultimodalEvaluator.evaluate(data["samples"])
    ExperimentTracker.log_run(f"multimodal_{req.benchmark_name}", req.config, metrics)
    ResearchReportGenerator.generate(f"multimodal_{req.benchmark_name}", req.config, metrics)
    return {"benchmark": req.benchmark_name, "metrics": metrics}


@router.get("/eval/experiments")
def list_experiments():
    """List all logged experiment runs for auditing and reproducibility."""
    return {"experiments": ExperimentTracker.list_runs()}

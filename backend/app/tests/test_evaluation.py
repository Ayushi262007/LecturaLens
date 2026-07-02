from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.core.config import settings
from backend.app.services.evaluation.llm_evaluator import LLMEvaluator
from backend.app.services.evaluation.retrieval_evaluator import RetrievalEvaluator
from backend.app.services.evaluation.statistical_analyzer import StatisticalAnalyzer

client = TestClient(app)
PREFIX = settings.API_V1_STR


def test_create_and_load_benchmark():
    payload = {
        "name": "test_qa",
        "samples": [
            {"query": "What is AI?", "ground_truth": "AI is intelligence.", "answer": "AI is intelligence."}
        ],
    }
    resp = client.post(f"{PREFIX}/eval/benchmark", json=payload)
    assert resp.status_code == 201
    load_resp = client.get(f"{PREFIX}/eval/benchmark/test_qa")
    assert load_resp.status_code == 200
    assert len(load_resp.json()["samples"]) == 1


def test_llm_evaluator_unit():
    samples = [
        {"answer": "Backpropagation minimizes error.", "ground_truth": "Backpropagation minimizes error."},
        {"answer": "Neural networks are cool.", "ground_truth": "Neural networks are used in AI."},
    ]
    metrics = LLMEvaluator.evaluate(samples)
    assert "ROUGE_L" in metrics
    assert 0.0 <= metrics["ROUGE_L"] <= 1.0
    assert "Exact_Match" in metrics


def test_retrieval_evaluator_unit():
    samples = [
        {"retrieved_ids": ["a", "b", "c"], "relevant_ids": ["a", "d"]},
    ]
    metrics = RetrievalEvaluator.evaluate(samples, k=3)
    assert "Recall@3" in metrics
    assert "MRR" in metrics


def test_statistical_analyzer():
    stats = StatisticalAnalyzer.describe("test_metric", [0.8, 0.85, 0.9, 0.75])
    assert stats["n"] == 4
    assert 0.0 <= stats["mean"] <= 1.0


def test_run_llm_eval_api():
    # Create benchmark first
    client.post(f"{PREFIX}/eval/benchmark", json={
        "name": "api_test",
        "samples": [{"query": "Q", "ground_truth": "A", "answer": "A"}],
    })
    resp = client.post(f"{PREFIX}/eval/run/llm", json={"benchmark_name": "api_test"})
    assert resp.status_code == 200
    assert "metrics" in resp.json()


def test_list_experiments():
    resp = client.get(f"{PREFIX}/eval/experiments")
    assert resp.status_code == 200
    assert "experiments" in resp.json()

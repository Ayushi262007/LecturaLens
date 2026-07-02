#!/bin/bash
# run_experiments.sh
# Master script for executing reproducible evaluation runs.

set -e

echo "Starting Reproducible Evaluation Pipeline..."

# 1. Activate Environment
source venv/bin/activate

# 2. Ensure deterministic seeds
export PYTHONHASHSEED=42
export CUBLAS_WORKSPACE_CONFIG=:4096:8

# 3. Run LLM Evaluation
echo "Running LLM Eval..."
python -m backend.app.scripts.run_eval --module llm --dataset SQuAD_edu

# 4. Run RAG Retrieval Evaluation
echo "Running Retrieval Eval..."
python -m backend.app.scripts.run_eval --module retrieval --dataset Custom_Lectures

# 5. Generate Final Report
echo "Packaging metrics into PDF report..."
python -m backend.app.services.evaluation.report_generator --export-pdf

echo "Reproducibility Pipeline Complete. Artifacts saved in storage/processed/reports/"

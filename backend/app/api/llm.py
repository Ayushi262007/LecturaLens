import time
from fastapi import APIRouter, status
from pydantic import BaseModel
from typing import List, Dict, Any

from backend.app.core.logger import logger
from backend.app.services.llm.provider_layer import LLMProviderLayer
from backend.app.services.llm.prompt_builder import PromptBuilder
from backend.app.services.llm.context_optimizer import ContextOptimizer
from backend.app.services.llm.reasoning_engine import ReasoningEngine
from backend.app.services.llm.difficulty_adapter import DifficultyAdapter
from backend.app.services.llm.citation_validator import CitationValidator
from backend.app.services.llm.hallucination_detector import HallucinationDetector
from backend.app.services.llm.response_formatter import ResponseFormatter
from backend.app.services.llm.evaluator import LLMEvaluator

router = APIRouter()
_provider = LLMProviderLayer()
_engine = ReasoningEngine(_provider)

class ReasoningRequest(BaseModel):
    query: str
    context: str
    citations: List[dict]
    level: str = "intermediate"

@router.post("/answer", status_code=status.HTTP_200_OK)
def generate_answer(req: ReasoningRequest):
    """
    Module 13: The main API endpoint for LLM Reasoning.
    Consumes output directly from Phase 6 (RAG).
    """
    start_time = time.time()
    logger.info("Executing LLM Reasoning Pipeline")
    
    # 1. Optimize Context
    opt_context = ContextOptimizer.optimize(req.context)
    
    # 2. Build Prompt
    base_prompt = PromptBuilder.build(opt_context, req.query)
    
    # 3. Adapt Difficulty
    final_prompt = DifficultyAdapter.adapt(base_prompt, req.level)
    
    # 4. Generate Answer
    raw_answer = _engine.answer(final_prompt)
    
    # 5. Safety Checks
    CitationValidator.validate(raw_answer, opt_context)
    h_score = HallucinationDetector.detect(raw_answer, opt_context)
    
    # 6. Format Response
    response = ResponseFormatter.format(raw_answer, req.citations, confidence=1.0-h_score)
    
    # 7. Evaluate
    latency = round((time.time() - start_time) * 1000, 2)
    LLMEvaluator.evaluate(latency, h_score)
    
    return response

# Future Research Roadmap

## Short-Term Objectives (0-6 Months)
1. **Dynamic Model Swapping via Triton:** Migrate from in-memory PyTorch loading to NVIDIA Triton Inference Server for zero-downtime model updates.
2. **Bayesian Knowledge Tracing (BKT):** Upgrade the Phase 8 Knowledge Estimator from an exponential moving average to a full Hidden Markov Model (BKT).

## Medium-Term Objectives (6-12 Months)
1. **Cross-Attention Multimodal Embeddings:** Replace independent SentenceTransformers with a joint vision-language model (e.g., SigLIP) natively encoding image patches alongside transcript tokens.
2. **Federated Learning for Learner Profiles:** Implement local, on-device training loops so personalized difficulty adapters preserve complete data privacy.

## Long-Term Vision (1+ Years)
1. **Neuro-Symbolic Automated Theorem Proving:** Extend the Knowledge Graph to support formal logical entailment, allowing the AI to mathematically prove its generated answers are correct rather than relying on statistical NLI hallucination detectors.

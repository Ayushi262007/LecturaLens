# Technical Architecture Documentation

## Overview
The AI Video Understanding System is a decoupled, microservice-oriented platform designed to extract, fuse, and reason over multimodal educational data. It strictly adheres to SOLID principles and Clean Architecture.

## Component Layers

### 1. Perception Layer (Phases 2-4)
- **Audio Extraction:** FFmpeg pipeline processing 16kHz WAV.
- **Visual Extraction:** OpenCV generators avoiding RAM exhaustion.
- **ASR & OCR:** Whisper and EasyOCR converting raw signals to tokens.

### 2. Knowledge Fusion Layer (Phase 5)
- **Entity Linking:** Canonicalizes concepts (e.g., "NN" -> "Neural Network").
- **Graph Construction:** NetworkX DiGraph representing SVO (Subject-Verb-Object) relationships.

### 3. Reasoning Layer (Phases 6-7)
- **Hybrid RAG:** Fuses Vector (Qdrant), Graph (Neo4j), and Metadata (Postgres).
- **Anti-Hallucination:** Strict citation validation against retrieved context.

### 4. Adaptive Learning Layer (Phase 8)
- **Knowledge Estimator:** Exponentially weighted moving average of quiz scores.
- **SRS Scheduler:** SM-2 spaced repetition algorithm for flashcards.

## Deployment Topology
Designed for Kubernetes orchestration with asynchronous Celery workers handling GPU-bound inference.

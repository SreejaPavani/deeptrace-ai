# DeepTrace AI Architecture

DeepTrace AI is a modular multimodal deepfake and AI-generated media forensics platform designed around **probabilistic assessment** rather than binary claims.

## Service Boundaries

- **Frontend (`frontend/`)**: React + TypeScript + Vite single-page application covering public transparency pages, authentication, forensic workspace (`/app/analyses/:analysisId/*`), shared read-only reports, and admin model ops.
- **API Service (`backend/`)**: FastAPI + SQLAlchemy backend providing JWT/API-key auth, media ingestion, WebSocket progress streaming, forensic evidence endpoints, PDF/JSON report export, feedback capture, webhooks, and audit logs.
- **ML Forensics Engine (`ml/`)**: Standalone Python package combining OpenCV preprocessing/ELA/FFT spectral analysis with PyTorch CNN spatial feature scoring, Vision Transformer patch-consistency analysis, Grad-CAM/attention overlays, uncertainty intervals, and ensemble fusion.
- **Workers (`workers/`)**: Celery task definitions for horizontal GPU/CPU scaling (with an automatic local thread-pool executor fallback when `USE_CELERY=false`).
- **Shared Contracts (`shared/`)**: JSON schemas and taxonomy definitions guaranteeing consistent probabilistic terminology across frontend, backend, ML, and reports.

## Pipeline Stages

1. `ingested` — File verified, SHA-256 hashed, metadata & C2PA markers inspected.
2. `faces_detected` — Keyframes sampled (video), faces localized & cropped, landmark/quality checks run.
3. `cnn_done` — Spatial CNN artifact model scores full frame and face crops.
4. `vit_done` — Vision Transformer patch self-consistency analyzer scores global & local coherence.
5. `heatmaps_ready` — Grad-CAM, ViT attention rollout, ELA, FFT spectrum, and suspicious bounding boxes persisted.
6. `completed` — Calibrated ensemble score, 95% confidence interval, disagreement index, and quality warnings finalized.

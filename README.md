# DeepTrace AI — Multimodal Deepfake & AI-Generated Media Forensics Platform

**DeepTrace AI** is a full-stack probabilistic media forensics platform combining **Python, PyTorch, OpenCV, CNNs, Vision Transformers, FastAPI, SQLAlchemy, and React (TypeScript + Vite)**.

> **Responsible AI Positioning:** DeepTrace AI is strictly a **probabilistic detection and triage tool**. It reports calibrated likelihood estimates, 95% confidence intervals, qualitative indicator bands, media-quality warnings, and inter-model disagreement—never binary proof of whether media is authentic or fake.

---

## Features

- **Image & Video Upload:** Drag-and-drop single uploads (`/app/upload`) and multi-file batch triage (`/app/batch`).
- **Multimodal ML Forensics Engine (`ml/deeptrace_ml/`):**
  - **Spatial Residual CNN (PyTorch):** Steganalysis Rich Model (SRM) high-pass residual convolutions + local noise-floor variance + chroma gradient correlation, producing Grad-CAM-style saliency maps.
  - **Vision Transformer Patch Analyzer (PyTorch):** `12×12` patch descriptors passed through multi-head self-attention to produce attention rollout heatmaps and global coherence scores.
  - **Error Level Analysis (ELA) & 2D FFT Spectrum:** OpenCV recompression variance maps and Hann-windowed radial frequency analysis.
  - **Facial & Temporal Consistency:** OpenCV face detection, bilateral illumination symmetry, sharpness mismatch, Lab color-channel shift, eye-zone contrast checks, and video frame-to-frame jitter/drift timelines.
- **Interactive Visual Forensics Workspace:**
  - Layer switcher (`Fused Anomaly`, `Grad-CAM CNN`, `ViT Attention`, `ELA Residual`, `FFT Spectrum`, `Original`).
  - Live overlay opacity slider, interactive ROI bounding boxes, and draggable **Split Compare** slider.
  - Video frame-by-frame SVG anomaly timeline with hover inspection.
- **Forensic PDF & JSON Reports:** ReportLab PDF generation with embedded overlays, disclaimers, limitations, and expiring/revocable read-only share links (`/shared/reports/:shareToken`).
- **Human-in-the-Loop & Governance:** Analyst notes/feedback, API keys (`X-API-Key`), webhooks, configurable data retention, and an admin Model Ops console (`/admin/*`).

---

## Project Structure

```text
deeptrace-ai/
├── frontend/       # React + TypeScript + Vite SPA (all public, auth, app, shared & admin routes)
├── backend/        # FastAPI + SQLAlchemy 2.0 + Alembic + ReportLab PDF + WebSockets
├── ml/             # Standalone PyTorch + OpenCV forensics engine, training & eval scripts
├── workers/        # Celery GPU/CPU worker tasks (local thread-pool fallback enabled by default)
├── shared/         # JSON schemas & probabilistic likelihood taxonomy
├── infra/          # Docker Compose (Postgres, Redis, MinIO, GPU override, Nginx)
├── docs/           # Architecture, route map, responsible AI policy, model cards, threat model
└── scripts/        # Seed script, weights check, latency benchmark
```

---

## Quick Start (Local Windows / PowerShell)

### 1. Prerequisites
- Python `3.10+` (PyTorch, OpenCV, FastAPI, SQLAlchemy, ReportLab)
- Node.js `18+` (for the React + Vite frontend)

### 2. Backend & ML Setup
```powershell
python -m venv --system-site-packages .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt -r ml\requirements.txt
.\.venv\Scripts\python.exe scripts\seed_demo_analyses.py
```

The seed script creates:
- SQLite database at `backend/data/deeptrace.db`
- **3 analyzed images + 1 analyzed video** with real PyTorch/OpenCV heatmaps, face crops, and timelines
- **3 PDF forensic reports** and a public demo share link (`/shared/reports/demo-forensic-report-2026`)
- Demo accounts:
  - **Admin / Lead Analyst:** `analyst@deeptrace.ai` / `DeepTrace!2026`
  - **Analyst Reviewer:** `reviewer@deeptrace.ai` / `Reviewer!2026`

### 3. Start the Backend API (Terminal 1)
```powershell
$env:PYTHONPATH = "$PWD\ml;$PWD\backend"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
- API Docs (OpenAPI / Swagger): `http://127.0.0.1:8000/docs`
- Health Probe: `http://127.0.0.1:8000/health`

### 4. Install & Start the Frontend (Terminal 2)
```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```
Open `http://127.0.0.1:5173` in your browser.

---

## Running Tests & Benchmarks

```powershell
$env:PYTHONPATH = "$PWD\ml;$PWD\backend"
.\.venv\Scripts\python.exe -m unittest discover -s ml\tests -v
.\.venv\Scripts\python.exe -m unittest discover -s backend\tests -v
.\.venv\Scripts\python.exe scripts\benchmark_inference.py
```

---

## Model Weights & Runtime Mode

By default, the ML engine runs in **`signal_calibrated_baseline`** mode so every uploaded image and video undergoes genuine PyTorch residual-CNN, PyTorch patch-attention, OpenCV face/landmark, ELA, 2D FFT, and temporal analysis with zero external weight downloads. For benchmark-grade deepfake classification accuracy, place fine-tuned checkpoints in `ml/weights/`:
- `ml/weights/efficientnet_b4_forensics.pt`
- `ml/weights/vit_b16_forensics.pt`

Training and calibration utilities are provided under `ml/training/`.

---

## Production Deployment (Docker Compose)

```bash
docker compose -f infra/docker-compose.yml up --build
# With NVIDIA GPU worker:
docker compose -f infra/docker-compose.yml -f infra/docker-compose.gpu.yml up --build
```

---

## Documentation

- [Architecture](docs/architecture.md)
- [Full Route Map](docs/route-map.md)
- [Responsible AI Policy](docs/responsible-ai.md)
- [API Guide](docs/api-guide.md)
- [Threat Model](docs/threat-model.md)
- [CNN Model Card](docs/model-cards/cnn-spatial-v1.md)
- [ViT Model Card](docs/model-cards/vit-global-v1.md)

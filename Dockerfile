# ---- Stage 1: Build React + TypeScript + Vite frontend ----
FROM node:22-alpine AS frontend-builder
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm ci --no-audit --no-fund || npm install --no-audit --no-fund
COPY frontend/ ./
# Same-origin API & WebSocket routing in production single-container mode
ENV VITE_API_BASE_URL=/api/v1
RUN npm run build

# ---- Stage 2: Python + PyTorch (CPU) + OpenCV + FastAPI runtime ----
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/backend:/app/ml:/app \
    APP_ENV=production \
    AUTO_SEED_DEMO=true \
    PORT=8080 \
    STORAGE_BACKEND=local \
    LOCAL_STORAGE_DIR=/app/backend/data/storage \
    DATABASE_URL=sqlite:////app/backend/data/deeptrace.db \
    ML_DEVICE=cpu \
    OMP_NUM_THREADS=1 \
    OPENBLAS_NUM_THREADS=1 \
    MKL_NUM_THREADS=1

WORKDIR /app

# OpenCV headless & media decoding system deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    libglib2.0-0 \
    libgl1 \
    libsm6 \
    libxext6 \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.prod.txt /app/backend/requirements.prod.txt
RUN pip install --no-cache-dir -r /app/backend/requirements.prod.txt

# Copy backend, ML engine, workers, shared contracts, and seed scripts
COPY shared /app/shared
COPY ml /app/ml
COPY backend /app/backend
COPY workers /app/workers
COPY scripts /app/scripts

# Copy built React SPA
COPY --from=frontend-builder /app/frontend/dist /app/frontend/dist

RUN mkdir -p /app/backend/data/storage

EXPOSE 8080

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8080} --workers 1"]

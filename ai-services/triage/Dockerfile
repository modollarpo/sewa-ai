# SEWA XAI — ai-services/triage/Dockerfile (CPU Edition)
# Multi-stage build — runtime image ~400MB vs ~3.5GB GPU build
#
# Stage 1: Builder — installs all deps including torch (for potential export)
# Stage 2: Runtime — only what's needed for ORT inference
#
# Target: Standard_F8s_v2 (8 vCPU / 16GB RAM) on Azure AKS
# Intel Ice Lake / Sapphire Rapids nodes: add --platform linux/amd64 for AVX-512

# ── Stage 1: Build ─────────────────────────────────────────────
FROM python:3.11-slim AS builder

WORKDIR /build
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 libglib2.0-0 libsm6 libxext6 libxrender-dev gcc g++ wget \
    && rm -rf /var/lib/apt/lists/*

# Install Python deps into /install (isolated from system)
COPY requirements.txt .

# PyTorch CPU-only index — significantly smaller than default (CUDA) wheel
RUN pip install --prefix=/install \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    -r requirements.txt


# ── Stage 2: Runtime ───────────────────────────────────────────
FROM python:3.11-slim AS runtime

# Cache-bust: placed as the FIRST runtime instruction so the entire stage
# (including COPY . .) is rebuilt and source edits are never served from a
# stale ACR quick-build layer cache.
ARG CACHE_BUST=1
RUN echo "triage build ${CACHE_BUST}"

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH="/app:/app/shared" \
    OMP_NUM_THREADS=1 \
    # Prevent ORT from spawning more threads than vCPU allocation
    # Override via env var in K8s deployment
    VCPU_COUNT=8 \
    MODEL_CACHE=/models \
    # ORT tuning: use all available cores, no profiling in prod
    ORT_PROFILING=0

# Runtime system libs only
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 libglib2.0-0 wget \
    && rm -rf /var/lib/apt/lists/*

# Copy installed packages from builder
COPY --from=builder /install /usr/local

# Copy source (explicit paths — bulk 'COPY . .' hits a stale ACR quick-build layer cache)
COPY main.py model.py safety_gating.py explainability_masked.py calibration_api.py model_registry.py registry_api.py drift_integration.py feature_extractor.py head_mc.py study_aggregation.py /app/
COPY shared /app/shared
COPY utils /app/utils


# Model cache directory (populated via AKS PVC in production)
RUN mkdir -p /models && chmod 755 /models

# Non-root user
RUN adduser --disabled-password --gecos '' aiuser \
    && chown -R aiuser:aiuser /app /models
USER aiuser

EXPOSE 8000

# Reduced healthcheck interval — startup can take ~30s for model load+warmup
HEALTHCHECK --interval=30s --timeout=10s --start-period=90s \
    CMD wget -qO- http://localhost:8000/health || exit 1

# Single uvicorn worker — ORT manages its own thread pool internally.
# Horizontal scaling: add replicas in K8s, NOT uvicorn workers.
CMD ["uvicorn", "main:app", \
     "--host", "0.0.0.0", \
     "--port", "8000", \
     "--workers", "1", \
     "--loop", "uvloop", \
     "--no-access-log"]

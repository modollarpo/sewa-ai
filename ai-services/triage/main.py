# SEWA XAI — ai-services/triage/main.py  (CPU-ONLY EDITION)
# GPU-Free Triage Engine — ONNX Runtime INT8 + Parallel Pipeline
#
# Latency budget (Standard_F8s_v2, 8 vCPU):
#   Preprocessing  : ~150ms
#   ONNX INT8 infer: ~350-600ms   (EfficientNet-B0 quantized)
#   Post-processing: ~50ms
#   Total target   : <800ms  ← well within 2-4s end-to-end SLA
#
# NHS DCB0129: All model outputs annotated with uncertainty flags.
# Clinician is ALWAYS in the loop — AI assists, never decides alone.

from __future__ import annotations
from typing import TYPE_CHECKING

import os
import io
import sys
import time
import asyncio
import logging
import base64
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional, List, Dict, Any, Union
from enum import Enum
from urllib.parse import urlparse

import numpy as np
import cv2
from PIL import Image

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field
import httpx
import uvicorn
from prometheus_client import REGISTRY, Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from pythonjsonlogger import jsonlogger

# Shared CPU inference engine — sys.path manipulation at runtime;
# ignored by type checkers (Pyrefly resolves via pyrefly.toml search_path)
sys.path.insert(0, str(Path(__file__).parent.parent / "shared"))
from cpu_inference_engine import registry, run_async, MicroBatchQueue  # type: ignore[import-untyped]

from utils.dicom_loader import load_dicom_from_url   # type: ignore[import-untyped]
from utils.preprocessing import preprocess_scan       # type: ignore[import-untyped]
from utils.conditions import CONDITION_MAP             # type: ignore[import-untyped]

try:
    from study_aggregation import aggregate_study_scores
except Exception:
    from .study_aggregation import aggregate_study_scores  # type: ignore


# Safety gating and explainability
try:
    from safety_gating import safety_orchestrator
    from explainability_masked import masked_hirescam
    from feature_extractor import feature_extractor
    SAFETY_ENABLED = True
except Exception as e:
    print(f"Safety modules not loaded: {e}", flush=True)
    safety_orchestrator = None
    masked_hirescam = None
    feature_extractor = None
    SAFETY_ENABLED = False

try:
    from head_mc import head_only_mc
    _HEAD_MC_IMPORT_ERROR: Exception | None = None
except Exception as _mc_e:
    logger.warning("Head-only MC init failed: %s", _mc_e)
    head_only_mc = None
    _HEAD_MC_IMPORT_ERROR = _mc_e

# Setup structured JSON logging
logger = logging.getLogger("sewa-triage")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler(sys.stdout)
formatter = jsonlogger.JsonFormatter(
    "%(asctime)s %(name)s %(levelname)s %(message)s %(module)s %(funcName)s %(lineno)d"
)
handler.setFormatter(formatter)
if not logger.handlers:
    logger.addHandler(handler)

# Prometheus metrics (defensive against duplicate registration in test reloaders)
try:
    REQUESTS_TOTAL = Counter(
        "triage_requests_total", "Total number of triage requests", ["status", "urgency"]
    )
except ValueError:
    REQUESTS_TOTAL = REGISTRY._names_to_collectors["triage_requests_total"]

try:
    INFERENCE_DURATION = Histogram(
        "triage_inference_duration_seconds", "Inference duration", ["modality", "body_part"]
    )
except ValueError:
    INFERENCE_DURATION = REGISTRY._names_to_collectors["triage_inference_duration_seconds"]

try:
    MODEL_LOADED = Gauge("triage_model_loaded", "1 if model is loaded, 0 otherwise")
except ValueError:
    MODEL_LOADED = REGISTRY._names_to_collectors["triage_model_loaded"]

try:
    QUEUE_SIZE = Gauge("triage_queue_size", "Current microbatch queue size")
except ValueError:
    QUEUE_SIZE = REGISTRY._names_to_collectors["triage_queue_size"]

# ── Configuration ──────────────────────────────────────────────
MODEL_CACHE   = Path(os.getenv("MODEL_CACHE", "/models"))
MODEL_VERSION = os.getenv("MODEL_VERSION", "v2.4.1")
# INT8 model preferred; fallback to FP32 ONNX; fallback to PT for export
INT8_MODEL    = MODEL_CACHE / f"triage_{MODEL_VERSION}_int8.onnx"
EMB_MODEL     = MODEL_CACHE / f"triage_{MODEL_VERSION}_emb.onnx"
FP32_MODEL    = MODEL_CACHE / f"triage_{MODEL_VERSION}.onnx"
PT_MODEL      = MODEL_CACHE / f"triage_{MODEL_VERSION}.pt"
DEMO_MODEL    = MODEL_CACHE / "triage_demo.onnx"
MODEL_ID      = "triage"
INPUT_SHAPE   = (1, 3, 224, 224)
# Honest backend label — set in lifespan /admin-reload from the file actually
# loaded. Never derived from "some file happens to exist" (audit: health always
# reported onnx-int8-cpu even when demo weights were serving predictions).
ACTIVE_BACKEND = "unknown"
DEMO_MODE      = True
FAIL_CLOSED_ON_MISSING_MODEL = os.getenv("FAIL_CLOSED_ON_MISSING_MODEL", "false").lower() == "true"
REQUIRE_SITE_CALIBRATION = os.getenv("REQUIRE_SITE_CALIBRATION", "false").lower() == "true"
READINESS_REQUIRE_SAFETY = os.getenv("READINESS_REQUIRE_SAFETY", "false").lower() == "true"

ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:3000,http://localhost:5000",
).split(",")

# Micro-batch queue — groups concurrent requests for amortised ORT overhead
_batch_queue: Optional[MicroBatchQueue] = None


# ── Lifespan — startup model loading + warmup ──────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    global _batch_queue, ACTIVE_BACKEND, DEMO_MODE

    model_path = _resolve_model()
    logger.info(f"[Triage] Loading ONNX model: {model_path}")
    registry.load(MODEL_ID, str(model_path))
    registry.warmup(MODEL_ID, INPUT_SHAPE, n=5)  # 5 warmup passes to prime CPU cache
    MODEL_LOADED.set(1)
    ACTIVE_BACKEND = _backend_for(model_path)
    DEMO_MODE = ACTIVE_BACKEND == "demo"
    if FAIL_CLOSED_ON_MISSING_MODEL and DEMO_MODE:
        raise RuntimeError(
            "FAIL_CLOSED_ON_MISSING_MODEL=true and no real ONNX model was found; refusing to start in demo mode."
        )
    if FAIL_CLOSED_ON_MISSING_MODEL and not SAFETY_ENABLED:
        raise RuntimeError(
            "FAIL_CLOSED_ON_MISSING_MODEL=true but the safety-gating modules failed to import; "
            "refusing to start without AdaBN/RMD/conformal gates."
        )

    # Initialize feature extractor (real embedding only; never random)
    if SAFETY_ENABLED and feature_extractor:
        try:
            fe_ok = feature_extractor.load(str(model_path))
            logger.info(f"[Triage] Feature extractor loaded={fe_ok} status={feature_extractor.status} dim={feature_extractor.feature_dim}")
            if FAIL_CLOSED_ON_MISSING_MODEL and not fe_ok:
                raise RuntimeError(f"FAIL_CLOSED_ON_MISSING_MODEL=true but feature extractor is unavailable: {feature_extractor.status}")
            # Prototype-only head-only MC (non-routing). Requires real PT checkpoint; never fabricated.
            if fe_ok and head_only_mc and getattr(head_only_mc, 'enabled', False):
                n_classes = len(CONDITION_MAP.get('CT_Head', CONDITION_MAP['default']))
                mc_ok = head_only_mc.load(num_classes=n_classes, embedding_dim=feature_extractor.feature_dim or 1280)
                logger.info(f"[Triage] Head-only MC loaded={mc_ok} status={getattr(head_only_mc,'status',None)}")
        except Exception as e:
            logger.warning(f"Feature extractor/head-MC init failed: {e}")
            if FAIL_CLOSED_ON_MISSING_MODEL:
                raise

    # Initialize safety gates (AdaBN, RMD, Conformal)
    if SAFETY_ENABLED and safety_orchestrator:
        try:
            # Try to load calibration
            safety_orchestrator.initialize()
            logger.info("[Triage] Safety gates initialized (AdaBN, RMD, Conformal)")
        except Exception as e:
            logger.warning(f"Safety gate init failed: {e}")
            if REQUIRE_SITE_CALIBRATION:
                raise RuntimeError(f"REQUIRE_SITE_CALIBRATION=true but safety gate init failed: {e}") from e
    if REQUIRE_SITE_CALIBRATION and not (
        SAFETY_ENABLED
        and safety_orchestrator
        and safety_orchestrator.rmd.fitted
        and safety_orchestrator.conformal.calibrated
    ):
        raise RuntimeError(
            "REQUIRE_SITE_CALIBRATION=true but site calibration (RMD fit / conformal threshold) is not loaded; "
            "refusing to start with unfitted safety gates."
        )

    _batch_queue = MicroBatchQueue(
        model_id=MODEL_ID,
        max_batch=int(os.getenv("MAX_BATCH_SIZE", "4")),
        max_wait_ms=float(os.getenv("MAX_BATCH_WAIT_MS", "50")),
    )
    _batch_queue.start()
    logger.info("[Triage] Startup complete — ready to serve")
    yield
    # Shutdown
    if _batch_queue:
        await _batch_queue.stop()
    MODEL_LOADED.set(0)
    logger.info("[Triage] Shutdown complete")


def _backend_for(model_path: Path) -> str:
    """Truthful backend label for the model file that was actually loaded."""
    if model_path == INT8_MODEL:
        return "onnx-int8-cpu"
    if model_path in (FP32_MODEL, EMB_MODEL):
        return "onnx-fp32-cpu"
    if model_path == DEMO_MODEL or model_path.name == "triage_demo.onnx":
        return "demo"
    # PT export / hot-reload path: quantise step writes INT8, so a non-demo ONNX
    # that is neither canonical file still counts as a real ONNX backend.
    return "onnx-int8-cpu" if str(model_path).endswith("_int8.onnx") else "onnx-fp32-cpu"


def _resolve_model() -> Path:
    """
    Pick the best available model file in priority order:
      1. INT8 ONNX (fastest — ~3-4x speedup on AVX-512)
      2. FP32 ONNX (good — ~1.5x speedup over PyTorch via graph optimisation)
      3. Auto-export PyTorch → ONNX → INT8 on first boot

    Production deployment: models are pre-exported and stored in Azure Blob,
    mounted into /models via AKS PVC (ReadOnlyMany).
    """
    if INT8_MODEL.exists():
        logger.info(f"[Triage] Using INT8 ONNX model: {INT8_MODEL}")
        return INT8_MODEL

    if EMB_MODEL.exists():
        logger.info(f"[Triage] Using embedding-bearing FP32 ONNX model: {EMB_MODEL}")
        return EMB_MODEL

    if FP32_MODEL.exists():
        logger.info(f"[Triage] Using FP32 ONNX model (INT8 not found): {FP32_MODEL}")
        return FP32_MODEL

    if PT_MODEL.exists():
        logger.warning("[Triage] No ONNX model found — exporting PyTorch → ONNX → INT8 on first boot")
        return _export_and_quantize(PT_MODEL)

    # Demo mode: create a tiny synthetic ONNX model for CI/testing
    logger.warning("[Triage] No model files found — running in DEMO mode (synthetic outputs)")
    return _create_demo_onnx_model()


def _export_and_quantize(pt_path: Path) -> Path:
    """Export PyTorch model to INT8 ONNX. Runs once on first boot if no ONNX exists."""
    try:
        from cpu_inference_engine import export_pytorch_to_onnx, quantize_model_int8 # type: ignore
        from model import load_model_checkpoint
        import torch

        model = load_model_checkpoint(version=MODEL_VERSION, num_classes=14)

        fp32_path = str(FP32_MODEL)
        export_pytorch_to_onnx(model, fp32_path, INPUT_SHAPE)
        int8_path = str(INT8_MODEL)
        quantize_model_int8(fp32_path, int8_path)
        return INT8_MODEL
    except Exception as e:
        logger.error(f"[Triage] Model export failed: {e}")
        raise


def _create_demo_onnx_model() -> Path:
    """Create a minimal ONNX model for CI/CD and demo environments."""
    try:
        import onnx
        from onnx import helper, TensorProto

        demo_path = DEMO_MODEL
        demo_path.parent.mkdir(parents=True, exist_ok=True)

        # Simple linear layer: (B, 3, 224, 224) → (B, 14)
        X = helper.make_tensor_value_info("image", TensorProto.FLOAT, [None, 3, 224, 224])
        Y = helper.make_tensor_value_info("logits", TensorProto.FLOAT, [None, 14])
        W_data = np.random.randn(14, 3 * 224 * 224).astype(np.float32) * 0.01
        W = helper.make_tensor("W", TensorProto.FLOAT, W_data.shape, W_data.flatten().tolist())
        flat_node = helper.make_node("Flatten", ["image"], ["flat"], axis=1)
        mm_node   = helper.make_node("Gemm", ["flat", "W"], ["logits"], transB=1)
        graph = helper.make_graph([flat_node, mm_node], "demo", [X], [Y], initializer=[W])
        model = helper.make_model(graph, opset_imports=[helper.make_opsetid("", 17)])
        onnx.save(model, str(demo_path))
        logger.info(f"[Triage] Demo ONNX model created: {demo_path}")
        return demo_path
    except ImportError:
        logger.error("onnx package not installed — cannot create demo model")
        raise


# ── FastAPI app ────────────────────────────────────────────────
app = FastAPI(
    title="SEWA XAI — Triage Engine (CPU Edition)",
    version="2.4.1",
    description=(
        "Critical findings detection for CT, MRI, X-Ray. "
        "CPU-only inference via ONNX Runtime INT8. "
        "Target latency: <800ms on 8-vCPU Azure F-series node."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
    allow_credentials=True,
)

# Mount additional routers
try:
    from calibration_api import router as calibration_router
    app.include_router(calibration_router)
    logger.info("[Triage] Calibration API mounted at /calibration")
except Exception as e:
    logger.warning(f"[Triage] Failed to mount calibration API: {e}")

try:
    from registry_api import router as registry_router
    app.include_router(registry_router)
    logger.info("[Triage] Model registry API mounted at /registry")
except Exception as e:
    logger.warning(f"[Triage] Failed to mount registry API: {e}")

# Drift monitoring
try:
    from drift_integration import drift_monitor
    DRIFT_ENABLED = True
    logger.info("[Triage] Drift monitoring integrated")
except Exception as e:
    logger.warning(f"[Triage] Failed to load drift monitoring: {e}")
    drift_monitor = None
    DRIFT_ENABLED = False

# ── Schemas ────────────────────────────────────────────────────
class Modality(str, Enum):
    CT   = "CT"
    MRI  = "MRI"
    XR   = "XR"
    US   = "US"
    PET  = "PET"
    PETCT = "PETCT"
    ECG  = "ECG"
    PATH = "PATH"   # Digital Pathology — Whole Slide Image tiles

class TriagePredictRequest(BaseModel):
    scan_id: str = Field(..., pattern=r"^[A-Z0-9\-_]{4,64}$")
    storage_url: Optional[str] = Field(None, pattern=r"^https?://.*")
    modality: Modality
    body_part: str = Field(..., min_length=2, max_length=50)
    model_version: str = MODEL_VERSION
    image_data: Optional[str] = None

class TriagePredictResponse(BaseModel):
    scan_id: str
    primary_finding: str
    snomed_code: str                       # FHIR/UK NHS Coding
    urgency: str                           # CRITICAL | URGENT | NORMAL
    confidence: float
    location: Optional[str]
    size: Optional[str]
    midline_shift: Optional[str]
    inference_ms: int
    model_version: str
    backend: str                           # "onnx-int8" | "onnx-fp32" | "demo"
    demo_mode: bool                        # true when synthetic demo weights serve the request
    all_findings: List[Dict[str, Any]]
    safety_gates: Optional[Dict[str, Any]] = None
    routing_decision: Optional[Dict[str, Any]] = None
    in_evaluated_scope: bool = True
    scope_status: str = "retrospective_public_ich_only"


EVALUATED_SCOPE_KEYS = {("CT", "HEAD")}


def _evaluate_modality_scope(modality: str, body_part: str) -> Dict[str, Any]:
    key = (str(modality).strip().upper(), str(body_part).strip().upper())
    if key in EVALUATED_SCOPE_KEYS:
        return {
            "in_evaluated_scope": True,
            "scope_status": "retrospective_public_ich_only",
            "evaluated_pathology": "ICH",
        }
    return {
        "in_evaluated_scope": False,
        "scope_status": "unevaluated_modality_scope",
        "evaluated_pathology": "ICH_CT_HEAD_ONLY",
    }

class StudySliceInput(BaseModel):
    slice_id: Optional[str] = Field(None, max_length=64)
    storage_url: Optional[str] = Field(None, pattern=r"^https?://.*")
    image_data: Optional[str] = None

class StudyTriagePrototypeRequest(BaseModel):
    scan_id: str = Field(..., pattern=r"^[A-Z0-9\-_]{4,64}$")
    modality: Modality
    body_part: str = Field(..., min_length=2, max_length=50)
    model_version: str = MODEL_VERSION
    site_id: Optional[str] = Field(None, max_length=64)
    scanner_profile: Optional[str] = Field(None, max_length=64)
    mc_passes: int = Field(10, ge=1, le=64)
    slices: List[StudySliceInput] = Field(..., min_length=1, max_length=256)

class StudyTriagePrototypeResponse(BaseModel):
    scan_id: str
    n_slices: int
    per_slice: List[Dict[str, Any]]
    study_aggregation: Dict[str, Any]
    inference_ms: int
    model_version: str
    backend: str
    demo_mode: bool
    prototype: bool = True
    not_for_clinical_use: bool = True
    thresholds_locked: bool = False
    routing_decision: Optional[Dict[str, Any]] = None
    head_only_mc: Optional[Dict[str, Any]] = None
    adabn_profile: Optional[Dict[str, Any]] = None
    safety_gates: Optional[Dict[str, Any]] = None
    disclaimer: str

class StudyV3LockedRequest(BaseModel):
    scan_id: str = Field(..., pattern=r"^[A-Z0-9\-_]{4,64}$")
    modality: Modality
    body_part: str = Field(..., min_length=2, max_length=50)
    model_version: str = MODEL_VERSION
    site_id: Optional[str] = Field(None, max_length=64)
    scanner_profile: Optional[str] = Field(None, max_length=64)
    mc_passes: int = Field(10, ge=1, le=64)
    slices: List[StudySliceInput] = Field(..., min_length=1, max_length=256)

class StudyV3LockedResponse(BaseModel):
    scan_id: str
    n_slices: int
    per_slice: List[Dict[str, Any]]
    study_aggregation: Dict[str, Any]
    inference_ms: int
    model_version: str
    backend: str
    demo_mode: bool
    prototype: bool = False
    not_for_clinical_use: bool = True
    thresholds_locked: bool = True
    lock_manifest: Dict[str, Any]
    routing_decision: Optional[Dict[str, Any]] = None
    head_only_mc: Optional[Dict[str, Any]] = None
    adabn_profile: Optional[Dict[str, Any]] = None
    safety_gates: Optional[Dict[str, Any]] = None
    disclaimer: str


# ── Inference pipeline ─────────────────────────────────────────
@app.post("/triage/predict", response_model=TriagePredictResponse)
async def predict(req: TriagePredictRequest) -> TriagePredictResponse:
    start = time.perf_counter()
    status = "error"
    urgency = "UNKNOWN"

    try:
        # 1. Load image
        image_array = await _load_image(req)

        # preprocess_scan returns float32 CHW ndarray — no torch conversion needed
        input_arr = preprocess_scan(image_array, req.modality, req.body_part)
        input_arr = input_arr[np.newaxis, ...]  # add batch dim → (1, C, H, W)

        # 3. ONNX INT8 inference via micro-batch queue
        if _batch_queue is not None:
            QUEUE_SIZE.set(_batch_queue._queue.qsize())
            logits = await _batch_queue.infer(input_arr[0])  # queue takes (C,H,W)
        else:
            input_name = registry._sessions[MODEL_ID].get_inputs()[0].name
            outputs = await run_async(MODEL_ID, {input_name: input_arr})
            logits = outputs[0][0]

        # 4. Softmax + decode
        probs = _softmax(logits)
        conditions = CONDITION_MAP.get(f"{req.modality}_{req.body_part}", CONDITION_MAP["default"])
        k = min(len(conditions), len(probs))
        results = sorted(
            [{"condition": c, "probability": round(float(p), 4)} for c, p in zip(conditions[:k], probs[:k])],
            key=lambda x: x["probability"],
            reverse=True,
        )

        primary    = results[0]
        finding    = primary["condition"]
        confidence = primary["probability"]
        urgency    = _classify_urgency(finding, confidence)

        # Apply safety gates (AdaBN, RMD, Conformal)
        safety_info = None
        features = None
        feature_status = "disabled"
        if SAFETY_ENABLED and safety_orchestrator:
            try:
                # Extract real penultimate embedding (never random). If unavailable,
                # safety gates remain degraded and routing fails closed to review.
                if feature_extractor:
                    features, feature_status = feature_extractor.extract_with_status(input_arr)
                else:
                    feature_status = "extractor_missing"

                if features is not None:
                    # Streaming EMA-AdaBN: update target-domain stats from real embeddings.
                    safety_orchestrator.adabn.warmup(features_batch=features)
                    safety_info = safety_orchestrator.process(features, confidence)
                else:
                    # No real embedding => do not fabricate RMD/AdaBN inputs.
                    safety_info = {
                        "features_adapted": False,
                        "adabn_applied": bool(safety_orchestrator.adabn.stats_updated),
                        "rmd": {"is_ood": None, "score": None, "threshold": safety_orchestrator.rmd.threshold, "active": safety_orchestrator.rmd.fitted},
                        "conformal": safety_orchestrator.conformal.get_routing_decision(confidence),
                        "safety_gates": ["adabn", "rmd", "conformal"],
                        "feature_status": feature_status,
                        "degraded": True,
                    }
                    # Fail closed when we cannot compute embedding-dependent gates.
                    safety_info["conformal"]["route_to_review"] = True
                    safety_info["conformal"]["auto_clear"] = False
                    safety_info["conformal"]["escalation_reason"] = list(safety_info["conformal"].get("escalation_reason", [])) + [f"feature_extractor_unavailable:{feature_status}"]
                    logger.warning(f"[Triage] Safety degraded for {req.scan_id}: feature extractor unavailable ({feature_status})")

                # Apply routing decision
                routing = safety_info.get("conformal", {})
                if routing.get("route_to_review") and not routing.get("auto_clear"):
                    # Escalate urgency conservatively when safety gates flag for review.
                    if urgency == "NORMAL":
                        urgency = "URGENT"
                    logger.info(f"[Triage] Safety gate escalation for {req.scan_id}: {routing.get('escalation_reason')}")
            except Exception as e:
                logger.warning(f"Safety gate processing failed: {e}")
                safety_info = {"degraded": True, "error": str(e), "conformal": {"route_to_review": True, "auto_clear": False, "escalation_reason": ["safety_processing_error"]}}
                if urgency == "NORMAL":
                    urgency = "URGENT" 
        
        # Apply drift monitoring adjustments
        if DRIFT_ENABLED and drift_monitor:
            try:
                await drift_monitor.check_drift()
                drift_adj = drift_monitor.get_drift_adjustment()
                if drift_adj.get("confidence_penalty", 0) > 0:
                    confidence = max(0.0, confidence - drift_adj["confidence_penalty"])
                if drift_adj.get("require_human_review") and urgency == "NORMAL":
                    urgency = "URGENT"
                pred_features = features if features is not None else np.zeros((1,512))
                await drift_monitor.report_prediction(req.scan_id, pred_features, {
                    "finding": finding, "confidence": confidence, "urgency": urgency
                })
            except Exception as e:
                logger.debug(f"Drift monitoring failed: {e}")

        inference_ms = int((time.perf_counter() - start) * 1000)
        logger.info(
            f"[Triage] {req.scan_id}: {finding} {urgency} {confidence:.3f} {inference_ms}ms",
            extra={
                "scan_id": req.scan_id,
                "modality": req.modality,
                "body_part": req.body_part,
                "finding": finding,
                "urgency": urgency,
                "confidence": confidence,
                "inference_ms": inference_ms,
                "safety_escalated": safety_info.get("conformal", {}).get("route_to_review", False) if safety_info else False
            }
        )

        # Record metrics
        INFERENCE_DURATION.labels(modality=req.modality, body_part=req.body_part).observe(inference_ms / 1000)
        status = "success"

        scope_meta = _evaluate_modality_scope(req.modality.value, req.body_part)
        routing_decision = dict(safety_info.get("conformal") or {}) if safety_info else {
            "route_to_review": False,
            "auto_clear": False,
            "escalation_reason": [],
        }
        if not scope_meta["in_evaluated_scope"]:
            routing_decision["route_to_review"] = True
            routing_decision["auto_clear"] = False
            reasons = list(routing_decision.get("escalation_reason") or [])
            if "unevaluated_modality_scope" not in reasons:
                reasons.append("unevaluated_modality_scope")
            routing_decision["escalation_reason"] = reasons
            if urgency == "NORMAL":
                urgency = "URGENT"
            if safety_info is not None:
                safety_info["scope"] = scope_meta

        response = TriagePredictResponse(
            scan_id=req.scan_id,
            primary_finding=finding,
            snomed_code=_get_snomed_code(finding),
            urgency=urgency,
            confidence=confidence,
            location=await asyncio.to_thread(_estimate_location, req.modality, req.body_part, finding),
            size=await asyncio.to_thread(_estimate_size, image_array, finding),
            midline_shift=await asyncio.to_thread(_estimate_midline, image_array, finding) if "head" in req.body_part.lower() else "N/A",
            inference_ms=inference_ms,
            model_version=req.model_version,
            backend=ACTIVE_BACKEND,
            demo_mode=DEMO_MODE,
            all_findings=results[:5],
            safety_gates=safety_info,
            routing_decision=routing_decision if safety_info or not scope_meta["in_evaluated_scope"] else None,
            in_evaluated_scope=scope_meta["in_evaluated_scope"],
            scope_status=scope_meta["scope_status"],
        )
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            f"[Triage] Prediction failed for {req.scan_id}: {e}",
            exc_info=True,
            extra={"scan_id": req.scan_id, "modality": req.modality, "body_part": req.body_part}
        )
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        REQUESTS_TOTAL.labels(status=status, urgency=urgency).inc()


async def _load_image(req: TriagePredictRequest) -> np.ndarray:
    return await _load_image_source(req.storage_url, req.image_data, req.scan_id)


async def _load_image_source(storage_url: Optional[str], image_data: Optional[str], scan_id: str) -> np.ndarray:
    if storage_url:
        parsed = urlparse(storage_url)
        if parsed.scheme != "https":
            raise HTTPException(status_code=400, detail="Invalid storage_url: Only HTTPS is allowed")

        # SSRF protection: block internal ranges and local hostnames
        blacklist = ("localhost", "127.0.0.1", "169.254.169.254", "::1", "metadata.google.internal")
        if parsed.hostname in blacklist or (parsed.hostname and parsed.hostname.startswith("10.")) or (parsed.hostname and parsed.hostname.startswith("192.168.")):
            logger.warning(f"[Triage] SSRF attempt blocked for scan_id {scan_id}: {parsed.hostname}")
            raise HTTPException(status_code=400, detail="Invalid storage_url: SSRF protection active")

        return await load_dicom_from_url(storage_url)

    if image_data:
        def decode() -> Optional[np.ndarray]:
            raw = base64.b64decode(image_data)
            arr = np.frombuffer(raw, dtype=np.uint8)
            return cv2.imdecode(arr, cv2.IMREAD_GRAYSCALE)

        try:
            decoded = await asyncio.to_thread(decode)
            if decoded is not None:
                return decoded
        except Exception as e:
            logger.error(f"[Triage] Image decode failed for scan_id {scan_id}: {e}")
            raise HTTPException(status_code=400, detail="Invalid base64 image data")

        logger.error(f"[Triage] cv2 failed to decode image for scan_id {scan_id}")
        raise HTTPException(status_code=400, detail="cv2 failed to decode image data")

    raise HTTPException(status_code=400, detail="Must provide either storage_url or image_data")


def _softmax(x: np.ndarray) -> np.ndarray:
    if x.size == 0:
        return x
    e = np.exp(x - x.max())
    return e / e.sum()

def _get_snomed_code(finding: str) -> str:
    """Map clinical findings to SNOMED CT codes (UK NHS / FHIR R4 aligned)."""
    snomed_map = {
        # Neuro/Head — CT
        "ICH": "116288000",
        "Ischemic Stroke": "422504002",
        "Hemorrhagic Stroke": "230690007",
        "Subdural Hematoma": "95453001",
        "Epidural Hematoma": "85828009",
        # Chest — CT/XR
        "Pulmonary Embolism": "59282003",
        "Pneumothorax": "36118008",
        "Tension Pneumothorax": "70083008",
        "Bowel Perforation": "315481005",
        "Aortic Dissection": "28169009",
        "Pneumonia": "233604007",
        "TB": "56717001",
        # ECG
        "Atrial Fibrillation": "49436004",
        "ST-Elevation MI": "401303003",
        "Bundle Branch Block": "6374002",
        "QTc Prolongation": "111975006",
        "Ventricular Tachycardia": "25569003",
        "Arrhythmia": "698247007",
        # Pathology (PATH) — WSI tissue classification
        "Invasive Carcinoma": "413448000",
        "Adenocarcinoma": "35917007",
        "High-Grade Dysplasia": "55452001",
        "Tuberculosis Granuloma": "56717001",
        "Malignancy": "363346000",
        "Inflammatory Infiltrate": "23583003",
    }
    return snomed_map.get(finding, "27313000")  # default: undetermined finding


def _classify_urgency(finding: str, confidence: float) -> str:
    """Classify urgency. High-confidence carcinoma is treated as URGENT for rapid MDT escalation."""
    CRITICAL = {
        "ICH", "Ischemic Stroke", "Hemorrhagic Stroke", "Tension Pneumothorax", "Saddle PE",
        "ST-Elevation MI", "Ventricular Tachycardia",      # ECG critical arrhythmias
    }
    URGENT = {
        "Pulmonary Embolism", "Pneumothorax", "Bowel Perforation", "Acute PE", "Aortic Dissection",
        "Atrial Fibrillation", "QTc Prolongation",         # ECG urgent
        "Invasive Carcinoma", "Adenocarcinoma", "Malignancy", "High-Grade Dysplasia",  # PATH urgent
    }
    if finding in CRITICAL:
        return "CRITICAL"
    if finding in URGENT or confidence > 0.75:
        return "URGENT"
    return "NORMAL"


def _estimate_location(modality: str, body_part: str, finding: str) -> str:
    return {
        "ICH": "Basal ganglia / cortical region", "Ischemic Stroke": "MCA territory",
        "Pulmonary Embolism": "Main pulmonary artery", "Pneumothorax": "Pleural space",
        "Pneumonia": "Lower lobe", "TB": "Upper lobe",
    }.get(finding, f"{body_part} region")


def _estimate_size(image: np.ndarray, finding: str) -> str:
    try:
        _, binary = cv2.threshold(image, 200, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if contours:
            x, y, w, h = cv2.boundingRect(max(contours, key=cv2.contourArea))
            return f"{w // 5}×{h // 5}mm (approx)"
    except cv2.error as e:
        logger.error(f"[Triage] OpenCV thresholding/contour error during size estimation: {e}")
    except Exception as e:
        logger.error(f"[Triage] Unexpected error during size estimation: {e}")
    return "See full report"


def _estimate_midline(image: np.ndarray, finding: str) -> str:
    if "ICH" in finding or "Stroke" in finding:
        h, w = image.shape[:2]
        diff = abs(float(np.mean(image[:, :w // 2])) - float(np.mean(image[:, w // 2:])))
        if diff > 20:   return f"{int(diff / 5)}mm shift"
        if diff > 8:    return "2-3mm shift"
        return "No significant shift"
    return "N/A"


# ── Health + metrics ───────────────────────────────────────────
# -- Study-level 2.5D prototype (internal, non-validated) ---------------------
async def _run_study_prototype(req: StudyTriagePrototypeRequest) -> Dict[str, Any]:
    start_t = time.perf_counter()
    per_slice: List[Dict[str, Any]] = []
    slice_scores: List[float] = []
    embeddings: List[np.ndarray] = []

    # Per-site/scanner AdaBN profile selection (prototype, non-routing). Never contaminates other profiles.
    adabn_profile = None
    if SAFETY_ENABLED and safety_orchestrator and req.site_id:
        safety_orchestrator.adabn.set_profile(req.site_id, req.scanner_profile)
        adabn_profile = safety_orchestrator.adabn.info()

    for idx, sl in enumerate(req.slices):
        image_array = await _load_image_source(sl.storage_url, sl.image_data, req.scan_id)
        input_arr = preprocess_scan(image_array, req.modality, req.body_part)
        input_arr = input_arr[np.newaxis, ...]

        if _batch_queue is not None:
            QUEUE_SIZE.set(_batch_queue._queue.qsize())
            logits = await _batch_queue.infer(input_arr[0])
        else:
            session = registry._sessions.get(MODEL_ID) or registry.load(MODEL_ID, str(_resolve_model()))
            input_name = session.get_inputs()[0].name
            outputs = await run_async(MODEL_ID, {input_name: input_arr})
            logits = outputs[0][0]

        probs = _softmax(logits)
        conditions = CONDITION_MAP.get(f"{req.modality}_{req.body_part}", CONDITION_MAP["default"])
        k = min(len(conditions), len(probs))
        results = sorted(
            [{"condition": c, "probability": round(float(p), 4)} for c, p in zip(conditions[:k], probs[:k])],
            key=lambda x: x["probability"],
            reverse=True,
        )
        primary = results[0]
        score = float(primary["probability"]) if primary.get("condition") != "Normal" else float(max((r["probability"] for r in results if r["condition"] != "Normal"), default=0.0))
        slice_scores.append(score)

        emb = None
        emb_status = "feature_extractor_missing"
        if feature_extractor:
            emb, emb_status = feature_extractor.extract_with_status(input_arr)
            if emb is not None:
                embeddings.append(np.asarray(emb, dtype=np.float32).reshape(-1))

        per_slice.append({
            "slice_index": idx,
            "slice_id": sl.slice_id or f"{req.scan_id}-slice-{idx:03d}",
            "primary_finding": primary["condition"],
            "positive_score_proxy": round(score, 6),
            "confidence": round(float(primary["probability"]), 4),
            "embedding_status": emb_status,
        })

    agg = aggregate_study_scores(slice_scores)

    # Study-level embedding: mean of valid slice embeddings (prototype only).
    study_embedding = None
    embedding_status = "no_valid_embeddings"
    if embeddings:
        study_embedding = np.mean(np.stack(embeddings, axis=0), axis=0, keepdims=True).astype(np.float32)
        embedding_status = "ok"

    # Head-only MC on study embedding (prototype-only, never routing).
    head_mc = None
    if head_only_mc is not None:
        if study_embedding is None:
            head_mc = {"status": "no_embedding", "measured": False, "passes": int(req.mc_passes), "prototype_only": True, "not_for_routing": True}
        else:
            head_mc = head_only_mc.predict(study_embedding, passes=int(req.mc_passes))
            head_mc["prototype_only"] = True
            head_mc["not_for_routing"] = True

    # Warm per-profile AdaBN state from valid study embeddings (non-transductive batch state update only).
    adabn_state = None
    adapted_embedding = study_embedding
    if SAFETY_ENABLED and safety_orchestrator and study_embedding is not None:
        try:
            safety_orchestrator.adabn.warmup(features_batch=study_embedding)
            adabn_state = safety_orchestrator.adabn.info()
            # Adapt only when source stats are loaded; if target stats are inactive, adapt() returns input.
            if safety_orchestrator.adabn.source_mean is not None:
                adapted_embedding = safety_orchestrator.adabn.adapt(study_embedding)
        except Exception as e:
            adabn_state = {"status": "warmup_failed", "error": str(e)}
            adapted_embedding = study_embedding

    # RMD score (measured only when fitted reference + valid matching embedding).
    rmd = {"status": "unavailable", "measured": False}
    if SAFETY_ENABLED and safety_orchestrator:
        if study_embedding is None:
            rmd = {"status": "no_embedding", "measured": False, "active": bool(safety_orchestrator.rmd.fitted)}
        elif not safety_orchestrator.rmd.fitted:
            rmd = {"status": "not_fitted", "measured": False, "active": False}
        else:
            try:
                # Fail closed on dim mismatch.
                emb_for_rmd = adapted_embedding if adapted_embedding is not None else study_embedding
                if safety_orchestrator.rmd.mean_bg is not None and emb_for_rmd.shape[1] != int(safety_orchestrator.rmd.mean_bg.shape[0]):
                    rmd = {
                        "status": "feature_dim_mismatch",
                        "measured": False,
                        "active": False,
                        "expected_dim": int(safety_orchestrator.rmd.mean_bg.shape[0]),
                        "got_dim": int(emb_for_rmd.shape[1]),
                    }
                else:
                    _, rel = safety_orchestrator.rmd.score(emb_for_rmd)
                    rmd_score = float(np.max(rel))
                    rmd = {
                        "status": "ok",
                        "measured": True,
                        "active": True,
                        "rmd_score": round(rmd_score, 6),
                        "threshold_runtime_default": float(safety_orchestrator.rmd.threshold),
                        "adabn_adapted_input": bool(safety_orchestrator.adabn.stats_updated),
                        "not_for_routing": True,
                    }
            except Exception as e:
                rmd = {"status": "error", "measured": False, "active": False, "error": str(e)}

    safety_gates = None
    if SAFETY_ENABLED and safety_orchestrator:
        safety_gates = {
            "adabn": (adabn_state or (adabn_profile or safety_orchestrator.adabn.info())),
            "rmd_active": bool(safety_orchestrator.rmd.fitted),
            "rmd": rmd,
            "conformal_calibrated": bool(safety_orchestrator.conformal.calibrated),
            "lock": safety_orchestrator.load_lock_manifest(),
            "embedding_status": embedding_status,
            "prototype_only": True,
            "not_for_routing": True,
        }

    inference_ms = int((time.perf_counter() - start_t) * 1000)
    return {
        "scan_id": req.scan_id,
        "n_slices": len(per_slice),
        "per_slice": per_slice,
        "study_aggregation": agg,
        "inference_ms": inference_ms,
        "model_version": req.model_version,
        "backend": ACTIVE_BACKEND,
        "demo_mode": DEMO_MODE,
        "prototype": True,
        "not_for_clinical_use": True,
        "thresholds_locked": False,
        "routing_decision": None,
        "head_only_mc": head_mc,
        "adabn_profile": adabn_state or adabn_profile,
        "safety_gates": safety_gates,
        "disclaimer": (
            "FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE. "
            "Prototype 2.5D study aggregation only; no v3 threshold is locked and "
            "this endpoint must not be used for clinical routing or auto-clearance."
        ),
    }


@app.post("/triage/study-prototype", response_model=StudyTriagePrototypeResponse)
async def study_triage_prototype(req: StudyTriagePrototypeRequest) -> StudyTriagePrototypeResponse:
    """Internal 2.5D study-aggregation prototype.

    FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.
    NOT VALIDATED FOR CLINICAL USE. NOT FOR ROUTING.
    v3 thresholds (lambda_v3/T_v3/tau_ood_v3/tau_epi_v3) are intentionally not applied.
    """
    try:
        result = await _run_study_prototype(req)
        return StudyTriagePrototypeResponse(**result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[Triage] Study prototype failed for {req.scan_id}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))




@app.post("/triage/study-v3-locked", response_model=StudyV3LockedResponse)
async def study_triage_v3_locked(req: StudyV3LockedRequest) -> StudyV3LockedResponse:
    """Locked v3 study endpoint. Refuses to emit routing unless a valid lock manifest exists.

    FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.
    NOT VALIDATED FOR CLINICAL USE.
    Fail-closed: missing/TBD/invalid lock manifest or unavailable measured gates => no auto-clear.
    """
    if not (SAFETY_ENABLED and safety_orchestrator):
        raise HTTPException(status_code=503, detail="Safety gates unavailable; locked v3 endpoint cannot operate.")

    lock = safety_orchestrator.load_lock_manifest()
    if not lock.get("locked"):
        return StudyV3LockedResponse(
            scan_id=req.scan_id,
            n_slices=0,
            per_slice=[],
            study_aggregation={"n_slices": 0, "methods": {}, "note": "Blocked: v3 lock manifest missing/invalid/TBD."},
            inference_ms=0,
            model_version=req.model_version,
            backend=ACTIVE_BACKEND,
            demo_mode=DEMO_MODE,
            prototype=False,
            not_for_clinical_use=True,
            thresholds_locked=False,
            lock_manifest=lock,
            routing_decision={
                "status": "blocked",
                "route_to_review": True,
                "auto_clear": False,
                "reason": lock.get("reason", "no_lock_manifest"),
                "not_for_clinical_use": True,
            },
            head_only_mc=None,
            adabn_profile=safety_orchestrator.adabn.info() if safety_orchestrator else None,
            safety_gates={"lock": lock, "prototype_only": False, "not_for_routing_until_locked": True},
            disclaimer=(
                "FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE. "
                "Locked v3 endpoint blocked because gate_v3_lock.json is missing, pending, or invalid. "
                "No v3 threshold is active and no routing decision is emitted."
            ),
        )

    # Manifest exists and is structurally locked. Still fail-closed.
    base = await _run_study_prototype(StudyTriagePrototypeRequest(**req.model_dump()))
    thresholds = (lock.get("thresholds") or {})
    lambda_v3 = float(thresholds["lambda_v3"])
    tau_ood_v3 = float(thresholds["tau_ood_v3"])
    tau_epi_v3 = float(thresholds["tau_epi_v3"])

    max_slice = float(((base.get("study_aggregation") or {}).get("methods") or {}).get("max_slice", {}).get("score", 1.0))
    score = max_slice

    safety = base.get("safety_gates") or {}
    rmd = (safety.get("rmd") or {})
    rmd_score = rmd.get("rmd_score") if rmd.get("measured") else None
    rmd_measured = bool(rmd.get("measured")) and rmd_score is not None
    rmd_active = bool(safety.get("rmd_active")) and rmd_measured

    head_mc = base.get("head_only_mc") or {}
    epi = head_mc.get("epistemic_variance_proxy")
    epi_measured = bool(head_mc.get("measured")) and epi is not None

    reasons = []
    degraded = False
    if (safety.get("embedding_status") != "ok"):
        reasons.append("missing_study_embedding"); degraded = True
    if not rmd_active:
        reasons.append(f"rmd_not_measured:{rmd.get('status')}"); degraded = True
    if not bool(safety.get("conformal_calibrated")):
        reasons.append("conformal_not_calibrated_runtime"); degraded = True
    adabn = (safety.get("adabn") or {})
    if not bool(adabn.get("stats_updated")):
        reasons.append("adabn_not_active"); degraded = True
    if not epi_measured:
        reasons.append(f"head_only_mc_not_measured:{head_mc.get('status')}"); degraded = True

    if score >= lambda_v3:
        reasons.append("above_lambda_v3")
    if epi_measured and float(epi) > tau_epi_v3:
        reasons.append("above_tau_epi_v3")
    if rmd_active and rmd_score is not None and float(rmd_score) > tau_ood_v3:
        reasons.append("above_tau_ood_v3")

    # Fail-closed: only non-escalated when all gates measured+active and all below/equal thresholds.
    can_auto_clear = (
        (not degraded)
        and score < lambda_v3
        and (epi_measured and float(epi) <= tau_epi_v3)
        and (rmd_active and rmd_score is not None and float(rmd_score) <= tau_ood_v3)
    )
    route_to_review = not can_auto_clear
    if not can_auto_clear and not reasons:
        reasons.append("fail_closed_default")

    return StudyV3LockedResponse(
        scan_id=req.scan_id,
        n_slices=base["n_slices"],
        per_slice=base["per_slice"],
        study_aggregation=base["study_aggregation"],
        inference_ms=base["inference_ms"],
        model_version=req.model_version,
        backend=ACTIVE_BACKEND,
        demo_mode=DEMO_MODE,
        prototype=False,
        not_for_clinical_use=True,
        thresholds_locked=True,
        lock_manifest=lock,
        routing_decision={
            "status": "review_required" if route_to_review else "standard_pathway_candidate",
            "route_to_review": route_to_review,
            "auto_clear": False,  # never autonomous clearance; workflow still requires consultant sign-off
            "reasons": reasons,
            "score_max_slice": score,
            "lambda_v3": lambda_v3,
            "tau_ood_v3": tau_ood_v3,
            "tau_epi_v3": tau_epi_v3,
            "rmd_score": rmd_score,
            "epistemic_variance_proxy": epi,
            "not_for_clinical_use": True,
            "requires_consultant_signoff": True,
        },
        head_only_mc=base.get("head_only_mc"),
        adabn_profile=base.get("adabn_profile"),
        safety_gates=base.get("safety_gates"),
        disclaimer=(
            "FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE. "
            "Locked v3 endpoint is fail-closed and not validated for clinical use; "
            "no autonomous clearance. Any non-escalated output still requires consultant radiologist sign-off."
        ),
    )

@app.get("/health")
async def health() -> JSONResponse:
    model_loaded = MODEL_ID in registry.loaded_models
    errors = []
    if not model_loaded:
        errors.append("model not loaded")
    overall = "degraded" if errors else "healthy"
    
    drift_status = {}
    if DRIFT_ENABLED and drift_monitor:
        try:
            drift_status = await drift_monitor.check_drift()
        except Exception:
            drift_status = {"error": "unavailable"}
    
    return JSONResponse(
        status_code=200,
        content={
            "status": overall,
            "service": "triage-engine",
            "version": "2.4.1",
            "backend": ACTIVE_BACKEND,
            "demo_mode": DEMO_MODE,
            "model_loaded": model_loaded,
            "models_loaded": registry.loaded_models,
            "latency_stats": registry.get_latency_stats(MODEL_ID) if model_loaded else {},
            # Truthful gate state: *_enabled is configuration, *_active is the
            # measured runtime state. RMD and conformal become active once the
            # exported calibration artefacts (calibration/site_calibration.json,
            # calibration/ood_reference.npz) are present — the orchestrator
            # restores the fitted statistics at startup. AdaBN additionally needs
            # target-domain feature batches, so it stays inactive until a target
            # stream is warmed; `adabn_source_loaded` shows whether the source
            # moments needed for that alignment were restored.
            "safety_gates": {
                "adabn_enabled": os.getenv("ENABLE_ADABN", "true"),
                "adabn_source_loaded": bool(safety_orchestrator and safety_orchestrator.adabn.source_mean is not None),
                "adabn_active": bool(safety_orchestrator and safety_orchestrator.adabn.stats_updated),
                "adabn_profile": (safety_orchestrator.adabn.info() if safety_orchestrator else None),
                "rmd_enabled": os.getenv("ENABLE_RMD", "true"),
                "rmd_active": bool(safety_orchestrator and safety_orchestrator.rmd.fitted),
                "conformal_enabled": os.getenv("ENABLE_CONFORMAL", "true"),
                "conformal_calibrated": bool(safety_orchestrator and safety_orchestrator.conformal.calibrated),
                "masked_hirescam": os.getenv("ENABLE_MASKED_HIRESCAM", "true"),
                "conformal_threshold": (
                    float(safety_orchestrator.conformal.threshold)
                    if safety_orchestrator
                    else float(os.getenv("CONFORMAL_THRESHOLD", "0.0298"))
                ),
                "feature_extractor": feature_extractor.info() if feature_extractor else {"status": "missing"},
                "head_only_mc": (head_only_mc.info() if head_only_mc else {"status": "missing"}),
                "v3_lock": (safety_orchestrator.load_lock_manifest() if safety_orchestrator else {"status": "missing"}),
            },
            "safety_degraded": bool(
                not SAFETY_ENABLED
                or not safety_orchestrator
                or not safety_orchestrator.adabn.stats_updated
                or not safety_orchestrator.rmd.fitted
                or not (feature_extractor and feature_extractor.status == "ready")
            ),
            "deployment_readiness": {
                "shadow_mode_runtime_ready": bool(model_loaded and SAFETY_ENABLED and safety_orchestrator and safety_orchestrator.rmd.fitted and safety_orchestrator.conformal.calibrated and safety_orchestrator.adabn.stats_updated and feature_extractor and feature_extractor.status == "ready"),
                "v3_locked_routing_ready": bool(model_loaded and SAFETY_ENABLED and safety_orchestrator and (safety_orchestrator.load_lock_manifest() or {}).get("locked") and safety_orchestrator.rmd.fitted and safety_orchestrator.conformal.calibrated and safety_orchestrator.adabn.stats_updated and feature_extractor and feature_extractor.status == "ready"),
                "v3_lock_status": ((safety_orchestrator.load_lock_manifest() or {}).get("status") if safety_orchestrator else "missing"),
                "not_for_clinical_use": True,
            },
            "model_registry": {
                "active_version": os.getenv("MODEL_VERSION", "v2.4.1"),
                "registry_enabled": True
            },
            "drift_monitoring": drift_status,
            "errors": errors,
        }
    )


@app.get("/readyz")
async def readyz() -> JSONResponse:
    """Readiness probe. Non-200 while the model is unloaded, or (when READINESS_REQUIRE_SAFETY=true)
    while safety gates are degraded. Liveness/truthful state stays on /health."""
    model_loaded = MODEL_ID in registry.loaded_models
    safety_degraded = bool(
        not SAFETY_ENABLED
        or not safety_orchestrator
        or not safety_orchestrator.adabn.stats_updated
        or not safety_orchestrator.rmd.fitted
        or not (feature_extractor and feature_extractor.status == "ready")
    )
    ready = model_loaded and not (READINESS_REQUIRE_SAFETY and safety_degraded)
    return JSONResponse(
        status_code=200 if ready else 503,
        content={
            "ready": ready,
            "model_loaded": model_loaded,
            "safety_degraded": safety_degraded,
            "readiness_requires_safety": READINESS_REQUIRE_SAFETY,
            "not_for_clinical_use": True,
        },
    )


@app.get("/metrics")
async def metrics(request: Request):
    """Prometheus metrics endpoint for scraping."""
    from fastapi.responses import JSONResponse, Response

    stats = registry.get_latency_stats(MODEL_ID) if MODEL_ID in registry.loaded_models else {}
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/explain/masked-hirescam")
async def explain_masked_hirescam(req: TriagePredictRequest):
    """Generate masked HiResCAM explanation with anatomical bone suppression."""
    try:
        if not SAFETY_ENABLED or not masked_hirescam:
            raise HTTPException(status_code=503, detail="Masked HiResCAM not available")
        
        # Load image
        image_array = await _load_image(req)
        # Generate explanation
        explanation = masked_hirescam.compute(image_array, np.array([]))
        return JSONResponse(content={
            "scan_id": req.scan_id,
            "explanation": explanation,
            "status": "success"
        })
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Masked HiResCAM failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ╔══════════════════════════════════════════════════════════╗
# ║  ADMIN — model hot-reload (called by CL service)          ║
# ╚══════════════════════════════════════════════════════════╝
@app.post("/admin/reload")
async def admin_reload(payload: dict) -> Dict[str, Any]:
    global MODEL_VERSION, ACTIVE_BACKEND, DEMO_MODE
    """
    Hot-reload the ONNX model without restarting the service.
    Called by the Continuous Learning service after a fine-tuning run completes.
    Accepts optional model_path override; otherwise resolves best model in MODEL_CACHE.
    """
    model_version = payload.get("model_version", MODEL_VERSION)
    model_path_str = payload.get("model_path", "")

    if model_path_str and Path(model_path_str).exists():
        model_path = Path(model_path_str)
    else:
        # Resolve best available
        cache = Path(MODEL_CACHE)
        int8 = cache / f"triage_{model_version}_int8.onnx"
        fp32 = cache / f"triage_{model_version}.onnx"
        if int8.exists():
            model_path = int8
        elif fp32.exists():
            model_path = fp32
        else:
            existing = sorted(cache.glob(f"triage_{model_version}*.onnx"))
            if existing:
                model_path = existing[-1]
            else:
                raise HTTPException(404, f"No model found for version {model_version}")

    try:
        # Unload old model
        if MODEL_ID in registry.loaded_models:
            registry.unload(MODEL_ID)
            await asyncio.sleep(0.5)  # allow in-flight inferences to drain

        # Load new model
        model_path_str_resolved = str(model_path)
        registry.load(MODEL_ID, model_path_str_resolved)
        registry.warmup(MODEL_ID, INPUT_SHAPE, n=3)
        MODEL_LOADED.set(1)

        # Update global version
        MODEL_VERSION = model_version
        # Update model file paths
        globals()["INT8_MODEL"] = MODEL_CACHE / f"triage_{model_version}_int8.onnx"
        globals()["FP32_MODEL"] = MODEL_CACHE / f"triage_{model_version}.onnx"
        ACTIVE_BACKEND = _backend_for(model_path)
        DEMO_MODE = ACTIVE_BACKEND == "demo"

        logger.info(f"Model hot-reloaded: {model_version} from {model_path} (backend={ACTIVE_BACKEND})")
        return {
            "status": "reloaded",
            "model_version": model_version,
            "model_path": model_path_str_resolved,
            "backend": ACTIVE_BACKEND,
            "demo_mode": DEMO_MODE,
        }
    except Exception as e:
        logger.error(f"Model reload failed: {e}", exc_info=True)
        raise HTTPException(500, f"Model reload failed: {e}")


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        workers=1,            # single worker — ORT uses its own thread pool
        loop="uvloop",        # faster event loop
        access_log=False,     # reduce I/O overhead
    )

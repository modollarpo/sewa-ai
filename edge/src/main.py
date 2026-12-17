# SEWA XAI — edge/src/main.py
# sewa-edge: Offline-first AI inference service
# Runs INT8 ONNX triage locally with 3-window CT preprocessing, SQLite queue,
# tamper-evident SHA-256 audit log, aligned batch cloud sync, and offline GSM SMS.
# © 2026 SEWA XAI — a Storegrill Inc Ltd company. Registered in England & Wales (14581073).

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import os
import sqlite3
import time
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import cv2
import httpx
import numpy as np
from fastapi import BackgroundTasks, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest
from pydantic import BaseModel, Field
from pythonjsonlogger import jsonlogger

from gsm_modem import GsmModemError, GsmModemSmsClient

# ── Structured logging ────────────────────────────────────────────────────
logger = logging.getLogger("sewa-edge")
logger.setLevel(logging.INFO)
_h = logging.StreamHandler()
_h.setFormatter(jsonlogger.JsonFormatter("%(asctime)s %(name)s %(levelname)s %(message)s"))
if not logger.handlers:
    logger.addHandler(_h)

# ── Configuration ─────────────────────────────────────────────────────────
BASE_DIR = Path(os.getenv("EDGE_DATA_DIR", "/app/data"))
MODEL_DIR = Path(os.getenv("MODEL_DIR", "/app/models"))
DB_PATH = BASE_DIR / "edge.db"
CLOUD_API = os.getenv("CLOUD_API_URL", "https://api.sewaxai.health").rstrip("/")
TENANT_ID = os.getenv("TENANT_ID", "")
EDGE_API_KEY = os.getenv("EDGE_API_KEY", "")
EDGE_NODE_ID = os.getenv("EDGE_NODE_ID", "edge-01")
SYNC_INTERVAL_SECS = int(os.getenv("SYNC_INTERVAL_SECS", "300"))
ALERT_SMS_RECIPIENTS = [
    r.strip() for r in os.getenv("ALERT_SMS_RECIPIENTS", "").split(",") if r.strip()
]
INT8_MODEL = MODEL_DIR / "triage_int8.onnx"

# ImageNet normalisation constants matching ai-services/triage/utils/preprocessing.py
_IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
_IMAGENET_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)

# 3-window CT Head presets (Brain, Subdural, Bone)
_CT_HEAD_WINDOWS: tuple[tuple[float, float], ...] = (
    (80.0, 40.0),     # Brain parenchyma
    (200.0, 80.0),    # Subdural
    (2800.0, 600.0),  # Calvarial bone
)

# ── Prometheus metrics ────────────────────────────────────────────────────
REQUESTS = Counter("edge_requests_total", "Total requests", ["status", "urgency"])
LATENCY = Histogram("edge_inference_ms", "Inference latency ms", ["modality"])
MODEL_STATE = Gauge("edge_model_loaded", "1=ONNX loaded, 0=unloaded")
QUEUE_DEPTH = Gauge("edge_sync_queue_depth", "Number of unsynced results pending upload")

# ── Condition routing table ───────────────────────────────────────────────
CONDITION_MAP: dict[str, list[str]] = {
    "CT_HEAD": ["Normal", "ICH"],
    "CT_CHEST": ["Normal", "Pulmonary Embolism", "Pneumothorax", "Pneumonia"],
    "XR_CHEST": ["Normal", "TB", "Pneumonia", "Pneumothorax"],
    "MRI_BRAIN": ["Normal", "Ischemic Stroke", "Brain Tumour"],
}
CRITICAL_FINDINGS = {"ICH", "Pulmonary Embolism", "Ischemic Stroke", "Pneumothorax"}
URGENT_FINDINGS = {"TB", "Pneumonia", "Brain Tumour"}

gsm_client = GsmModemSmsClient()
ort_session: Any = None


def _get_conn() -> sqlite3.Connection:
    """Open a SQLite connection to the local edge queue database."""
    return sqlite3.connect(str(DB_PATH))


def init_db() -> None:
    """Initialise local SQLite tables for offline scan queuing and chained audit logs."""
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    with _get_conn() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS scans (
                id               TEXT PRIMARY KEY,
                tenant_id        TEXT NOT NULL DEFAULT '',
                patient_mrn      TEXT NOT NULL DEFAULT 'UNKNOWN',
                accession_number TEXT NOT NULL DEFAULT '',
                dicom_uid        TEXT NOT NULL DEFAULT '',
                modality         TEXT NOT NULL,
                body_part        TEXT NOT NULL,
                status           TEXT NOT NULL DEFAULT 'pending',
                primary_finding  TEXT,
                urgency          TEXT,
                confidence       REAL,
                uncertainty      REAL,
                door_to_alert_ms INTEGER,
                device_mode      TEXT,
                created_at       TEXT NOT NULL,
                synced           INTEGER NOT NULL DEFAULT 0,
                sync_attempts    INTEGER NOT NULL DEFAULT 0,
                last_sync_at     TEXT
            );
            CREATE TABLE IF NOT EXISTS audit_log (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                scan_id     TEXT NOT NULL,
                action      TEXT NOT NULL,
                details     TEXT,
                timestamp   TEXT NOT NULL,
                prev_hash   TEXT NOT NULL,
                sha256_hash TEXT NOT NULL UNIQUE
            );
            CREATE INDEX IF NOT EXISTS idx_scans_synced ON scans (synced, created_at);
            CREATE INDEX IF NOT EXISTS idx_audit_scan ON audit_log (scan_id);
        """)
    logger.info("Edge SQLite database initialised", extra={"db": str(DB_PATH)})


def audit_write(scan_id: str, action: str, details: dict[str, Any]) -> None:
    """Append an entry to the SHA-256 chained audit log."""
    try:
        with _get_conn() as conn:
            last = conn.execute("SELECT sha256_hash FROM audit_log ORDER BY id DESC LIMIT 1").fetchone()
            prev_hash = last[0] if last else "genesis-block"
            ts = datetime.now(timezone.utc).isoformat()
            payload = json.dumps({"scan_id": scan_id, "action": action, "ts": ts, **details}, sort_keys=True)
            sha = hashlib.sha256((payload + prev_hash).encode("utf-8")).hexdigest()
            conn.execute(
                "INSERT INTO audit_log (scan_id, action, details, timestamp, prev_hash, sha256_hash) "
                "VALUES (?,?,?,?,?,?)",
                (scan_id, action, json.dumps(details), ts, prev_hash, sha),
            )
    except Exception as exc:
        logger.error("Audit write failed", extra={"error": str(exc)})


def load_model() -> None:
    """Load the INT8 ONNX triage model. Fails closed (ort_session=None) if unavailable."""
    global ort_session
    if not INT8_MODEL.exists():
        ort_session = None
        MODEL_STATE.set(0)
        logger.error("ONNX model not found — inference will fail closed (503)", extra={"expected": str(INT8_MODEL)})
        return

    try:
        import onnxruntime as ort  # type: ignore[import-untyped]

        opts = ort.SessionOptions()
        opts.intra_op_num_threads = int(os.getenv("ORT_THREADS", "4"))
        opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        ort_session = ort.InferenceSession(str(INT8_MODEL), sess_options=opts, providers=["CPUExecutionProvider"])
        MODEL_STATE.set(1)
        logger.info("INT8 ONNX model loaded", extra={"model": str(INT8_MODEL)})
    except Exception as exc:
        ort_session = None
        MODEL_STATE.set(0)
        logger.error("Failed to load ONNX model", extra={"error": str(exc)})


def _apply_hu_window(image: np.ndarray, ww: float, wc: float) -> np.ndarray:
    """Apply Hounsfield Unit windowing, returning float32 scaled to [0.0, 1.0]."""
    lower = wc - ww / 2.0
    upper = wc + ww / 2.0
    clipped = np.clip(image.astype(np.float32), lower, upper)
    return (clipped - lower) / (upper - lower) if upper > lower else np.zeros_like(clipped, dtype=np.float32)


def preprocess_edge_image(
    image_array: np.ndarray,
    modality: str,
    body_part: str,
    target_size: int = 224,
) -> np.ndarray:
    """
    Preprocess medical image into ImageNet-normalised (1, 3, H, W) float32 tensor.
    Uses 3-window CT Head Hounsfield stacking (Brain/Subdural/Bone) when modality='CT' & body_part='HEAD'.
    """
    mod = modality.strip().upper()
    bp = body_part.strip().upper()

    if mod == "CT" and bp == "HEAD" and image_array.ndim == 2:
        channels = [
            cv2.resize(_apply_hu_window(image_array, ww, wc), (target_size, target_size), interpolation=cv2.INTER_LINEAR)
            for ww, wc in _CT_HEAD_WINDOWS
        ]
        chw = np.stack(channels, axis=0).astype(np.float32)
    else:
        img_f = image_array.astype(np.float32)
        lo, hi = float(img_f.min()), float(img_f.max())
        scaled = (img_f - lo) / (hi - lo) if hi > lo else np.zeros_like(img_f, dtype=np.float32)
        resized = cv2.resize(scaled, (target_size, target_size), interpolation=cv2.INTER_LINEAR)
        if resized.ndim == 2:
            chw = np.stack([resized, resized, resized], axis=0)
        elif resized.shape[-1] == 1:
            chw = np.repeat(resized.transpose(2, 0, 1), 3, axis=0)
        else:
            chw = resized[:, :, :3].transpose(2, 0, 1)

    chw = (chw - _IMAGENET_MEAN[:, None, None]) / _IMAGENET_STD[:, None, None]
    return np.expand_dims(chw.astype(np.float32), axis=0)


def _softmax(logits: np.ndarray) -> np.ndarray:
    """Numerically stable softmax over 1D logits."""
    shifted = logits.astype(np.float32) - float(np.max(logits))
    exp = np.exp(shifted)
    return exp / float(np.sum(exp))


def run_inference(image_array: np.ndarray, modality: str, body_part: str) -> dict[str, Any]:
    """Run deterministic ONNX INT8 inference. Raises HTTPException(503) if model unloaded."""
    if ort_session is None:
        raise HTTPException(
            status_code=503,
            detail="ONNX triage model not loaded; edge service fails closed without mock inference.",
        )

    key = f"{modality.strip().upper()}_{body_part.strip().upper()}"
    conditions = CONDITION_MAP.get(key, ["Normal", "Abnormal Finding"])
    t0 = time.perf_counter()

    tensor = preprocess_edge_image(image_array, modality, body_part)
    input_name = ort_session.get_inputs()[0].name
    raw_out = np.asarray(ort_session.run(None, {input_name: tensor})[0][0], dtype=np.float32)
    probs = raw_out if np.isclose(float(np.sum(raw_out)), 1.0, atol=1e-2) and np.all(raw_out >= 0.0) else _softmax(raw_out)

    idx = int(np.argmax(probs))
    confidence = float(probs[idx])
    finding = conditions[idx] if idx < len(conditions) else f"Class_{idx}"
    # Shannon entropy normalised to [0, 1] as deterministic predictive uncertainty proxy
    eps = 1e-7
    entropy = -float(np.sum(probs * np.log(np.clip(probs, eps, 1.0))))
    max_ent = float(np.log(max(len(probs), 2)))
    uncertainty = min(1.0, max(0.0, entropy / max_ent))

    if finding in CRITICAL_FINDINGS and confidence >= 0.45:
        urgency = "CRITICAL"
    elif finding in URGENT_FINDINGS and confidence >= 0.50:
        urgency = "URGENT"
    elif finding == "Normal" or confidence < 0.40:
        urgency = "NORMAL"
    else:
        urgency = "ROUTINE"

    inference_ms = int((time.perf_counter() - t0) * 1000)
    all_findings = [
        {"condition": conditions[i] if i < len(conditions) else f"Class_{i}", "probability": round(float(p), 4)}
        for i, p in enumerate(probs)
    ]
    return {
        "primaryFinding": finding,
        "confidence": round(confidence, 4),
        "urgency": urgency,
        "uncertaintyScore": round(uncertainty, 4),
        "allFindings": all_findings,
        "inferenceMs": inference_ms,
        "deviceMode": "int8_onnx",
        "edgeVersion": "2.5.0",
    }


def _dispatch_offline_gsm_alert(scan_id: str, result: dict[str, Any]) -> None:
    """Send SMS via attached GSM modem for CRITICAL findings when recipients are configured."""
    if result["urgency"] != "CRITICAL" or not ALERT_SMS_RECIPIENTS:
        return
    if not gsm_client.is_configured:
        logger.warning("CRITICAL edge finding but GSM_SERIAL_PORT not configured", extra={"scan_id": scan_id})
        audit_write(scan_id, "GSM_SMS_SKIPPED", {"reason": "modem_not_configured"})
        return

    msg = (
        f"SEWA-EDGE CRITICAL: {result['primaryFinding']} "
        f"(conf={result['confidence']:.2f}) scan={scan_id[:8]}. Clinician review required."
    )
    for recipient in ALERT_SMS_RECIPIENTS:
        try:
            gsm_client.send_sms(recipient, msg)
            audit_write(scan_id, "GSM_SMS_SENT", {"recipient": recipient})
        except (GsmModemError, ValueError) as exc:
            logger.error("Offline GSM SMS failed", extra={"scan_id": scan_id, "recipient": recipient, "error": str(exc)})
            audit_write(scan_id, "GSM_SMS_FAILED", {"recipient": recipient, "error": str(exc)})


async def sync_pending_scans_once() -> dict[str, int]:
    """Batch-upload unsynced scans to POST /api/v1/edge-sync/sync (aligned with backend/src/routes/edgeSync.ts)."""
    if not EDGE_API_KEY or not TENANT_ID:
        logger.debug("Cloud sync skipped — EDGE_API_KEY or TENANT_ID not set")
        return {"synced": 0, "skipped": 0, "failed": 0}

    with _get_conn() as conn:
        rows = conn.execute(
            "SELECT id, patient_mrn, accession_number, dicom_uid, modality, body_part, "
            "primary_finding, urgency, confidence, uncertainty, created_at "
            "FROM scans WHERE synced=0 AND sync_attempts < 5 ORDER BY created_at ASC LIMIT 50"
        ).fetchall()

    QUEUE_DEPTH.set(len(rows))
    if not rows:
        return {"synced": 0, "skipped": 0, "failed": 0}

    scans_payload = [
        {
            "localId": r[0],
            "patientMrn": r[1],
            "accessionNumber": r[2] or r[0],
            "dicomInstanceUid": r[3] or r[0],
            "modality": r[4],
            "bodyPart": r[5],
            "primaryFinding": r[6],
            "priority": r[7],
            "confidence": r[8],
            "uncertaintyScore": r[9],
            "processedAt": r[10],
            "offlineQueued": True,
        }
        for r in rows
    ]

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(
                f"{CLOUD_API}/api/v1/edge-sync/sync",
                json={"edgeDeviceId": EDGE_NODE_ID, "scans": scans_payload},
                headers={
                    "Authorization": f"Bearer {EDGE_API_KEY}",
                    "X-Tenant-ID": TENANT_ID,
                    "Idempotency-Key": str(uuid.uuid4()),
                },
            )
    except Exception as exc:
        logger.warning("Cloud sync transport failed", extra={"error": str(exc)})
        with _get_conn() as conn:
            conn.executemany("UPDATE scans SET sync_attempts=sync_attempts+1 WHERE id=?", [(r[0],) for r in rows])
        return {"synced": 0, "skipped": 0, "failed": len(rows)}

    if resp.status_code not in (200, 201):
        with _get_conn() as conn:
            conn.executemany("UPDATE scans SET sync_attempts=sync_attempts+1 WHERE id=?", [(r[0],) for r in rows])
        return {"synced": 0, "skipped": 0, "failed": len(rows)}

    body = resp.json()
    done_ids = list(body.get("syncedIds", [])) + list(body.get("skippedIds", []))
    now_iso = datetime.now(timezone.utc).isoformat()
    with _get_conn() as conn:
        for sid in done_ids:
            conn.execute("UPDATE scans SET synced=1, last_sync_at=? WHERE id=?", (now_iso, sid))
            audit_write(sid, "CLOUD_SYNCED", {"endpoint": "/api/v1/edge-sync/sync"})

    return {
        "synced": int(body.get("syncedCount", len(done_ids))),
        "skipped": int(body.get("skippedCount", 0)),
        "failed": max(0, len(rows) - len(done_ids)),
    }


async def cloud_sync_loop() -> None:
    """Periodic background cloud sync loop."""
    while True:
        await asyncio.sleep(SYNC_INTERVAL_SECS)
        await sync_pending_scans_once()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    load_model()
    sync_task = asyncio.create_task(cloud_sync_loop())
    logger.info("SEWA Edge Node started", extra={"model_loaded": ort_session is not None})
    try:
        yield
    finally:
        sync_task.cancel()
        try:
            await sync_task
        except asyncio.CancelledError:
            pass


app = FastAPI(
    title="SEWA XAI Edge Inference Service",
    version="2.5.0",
    description="Offline-first clinical AI inference (fails closed without real ONNX model). Syncs to /api/v1/edge-sync/sync.",
    lifespan=lifespan,
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.get("/health")
async def health() -> dict[str, Any]:
    with _get_conn() as conn:
        unsync = int(conn.execute("SELECT COUNT(*) FROM scans WHERE synced=0").fetchone()[0])
    QUEUE_DEPTH.set(unsync)
    return {
        "status": "healthy" if ort_session is not None else "degraded_no_model",
        "modelLoaded": ort_session is not None,
        "gsmModemConfigured": gsm_client.is_configured,
        "unsyncedScans": unsync,
        "edgeNodeId": EDGE_NODE_ID,
    }


class PredictRequest(BaseModel):
    scan_id: Optional[str] = Field(default=None)
    patient_mrn: str = Field(default="UNKNOWN")
    accession_number: str = Field(default="")
    dicom_uid: str = Field(default="")
    modality: str = Field(default="CT")
    body_part: str = Field(default="Head")


@app.post("/predict")
async def predict(
    background_tasks: BackgroundTasks,
    modality: str = "CT",
    body_part: str = "Head",
    patient_mrn: str = "UNKNOWN",
    accession_number: str = "",
    dicom_uid: str = "",
    scan_id: Optional[str] = None,
    file: UploadFile = File(...),
) -> dict[str, Any]:
    """Decode uploaded image, run real ONNX inference, persist to SQLite, and dispatch GSM alert if critical."""
    raw = await file.read()
    arr = np.frombuffer(raw, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_UNCHANGED)
    if img is None:
        raise HTTPException(status_code=400, detail="Unable to decode uploaded image bytes")

    sid = scan_id or str(uuid.uuid4())
    result = run_inference(img, modality, body_part)
    LATENCY.labels(modality=modality.upper()).observe(result["inferenceMs"])
    REQUESTS.labels(status="ok", urgency=result["urgency"]).inc()

    now_iso = datetime.now(timezone.utc).isoformat()
    with _get_conn() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO scans "
            "(id, tenant_id, patient_mrn, accession_number, dicom_uid, modality, body_part, status, "
            "primary_finding, urgency, confidence, uncertainty, door_to_alert_ms, device_mode, created_at, synced) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,0)",
            (
                sid, TENANT_ID, patient_mrn, accession_number, dicom_uid, modality, body_part,
                "ai_complete", result["primaryFinding"], result["urgency"],
                result["confidence"], result["uncertaintyScore"], result["inferenceMs"],
                result["deviceMode"], now_iso,
            ),
        )
    audit_write(sid, "INFERENCE_COMPLETE", {"finding": result["primaryFinding"], "urgency": result["urgency"]})
    background_tasks.add_task(_dispatch_offline_gsm_alert, sid, result)
    return {"scanId": sid, "offlineQueued": True, **result}


@app.get("/scans/pending-sync")
async def pending_sync() -> dict[str, Any]:
    with _get_conn() as conn:
        rows = conn.execute(
            "SELECT id, modality, urgency, created_at, sync_attempts FROM scans WHERE synced=0 ORDER BY created_at ASC"
        ).fetchall()
    return {
        "pending": [
            {"id": r[0], "modality": r[1], "urgency": r[2], "createdAt": r[3], "syncAttempts": r[4]}
            for r in rows
        ]
    }


@app.post("/sync/trigger")
async def trigger_sync() -> dict[str, int]:
    """Immediately execute one aligned batch sync pass."""
    return await sync_pending_scans_once()


@app.get("/audit-log")
async def audit_log(limit: int = 50) -> dict[str, Any]:
    with _get_conn() as conn:
        rows = conn.execute(
            "SELECT id, scan_id, action, details, timestamp, prev_hash, sha256_hash "
            "FROM audit_log ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return {
        "entries": [
            {
                "id": r[0], "scanId": r[1], "action": r[2],
                "details": json.loads(r[3]) if r[3] else {},
                "timestamp": r[4], "prevHash": r[5], "sha256Hash": r[6],
            }
            for r in rows
        ]
    }


@app.get("/metrics")
async def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

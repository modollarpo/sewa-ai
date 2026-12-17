"""Unit tests for SEWA XAI edge-offline service (no mock inference data)."""

from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from fastapi import HTTPException

EDGE_SRC = Path(__file__).resolve().parents[1] / "src"
if str(EDGE_SRC) not in sys.path:
    sys.path.insert(0, str(EDGE_SRC))

import main as edge_main  # noqa: E402
from gsm_modem import GsmModemError, GsmModemSmsClient  # noqa: E402


@pytest.fixture()
def isolated_db(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(edge_main, "BASE_DIR", tmp_path)
    monkeypatch.setattr(edge_main, "DB_PATH", tmp_path / "edge.db")
    edge_main.init_db()
    return tmp_path / "edge.db"


def test_fail_closed_when_model_unloaded(monkeypatch: pytest.MonkeyPatch) -> None:
    """Edge inference must fail closed (HTTP 503) rather than returning mock predictions."""
    monkeypatch.setattr(edge_main, "ort_session", None)
    img = np.zeros((224, 224), dtype=np.float32)
    with pytest.raises(HTTPException) as exc:
        edge_main.run_inference(img, "CT", "Head")
    assert exc.value.status_code == 503


def test_3window_ct_head_preprocessing_shape_and_range() -> None:
    """CT Head preprocessing must output ImageNet-normalised (1, 3, 224, 224) float32 tensor."""
    hu_slice = np.linspace(-1000.0, 1500.0, 256 * 256, dtype=np.float32).reshape(256, 256)
    tensor = edge_main.preprocess_edge_image(hu_slice, "CT", "Head")
    assert tensor.shape == (1, 3, 224, 224)
    assert tensor.dtype == np.float32
    # Brain, Subdural, and Bone channels must differ due to distinct HU windows
    assert not np.allclose(tensor[0, 0], tensor[0, 1])
    assert not np.allclose(tensor[0, 1], tensor[0, 2])


def test_deterministic_inference_with_onnx_session(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify run_inference computes deterministic softmax, entropy, and urgency from session outputs."""

    class _FakeOrtSession:
        def get_inputs(self):
            return [SimpleNamespace(name="input")]

        def run(self, _outputs, feed):
            assert feed["input"].shape == (1, 3, 224, 224)
            return [np.array([[0.15, 2.40]], dtype=np.float32)]

    monkeypatch.setattr(edge_main, "ort_session", _FakeOrtSession())
    hu_slice = np.full((128, 128), 60.0, dtype=np.float32)
    res = edge_main.run_inference(hu_slice, "CT", "Head")
    assert res["primaryFinding"] == "ICH"
    assert res["urgency"] == "CRITICAL"
    assert res["deviceMode"] == "int8_onnx"
    assert abs(sum(f["probability"] for f in res["allFindings"]) - 1.0) < 1e-3


def test_chained_audit_log_integrity(isolated_db: Path) -> None:
    """Verify SHA-256 chained audit log links each record to its predecessor."""
    edge_main.audit_write("scan-1", "INFERENCE_COMPLETE", {"urgency": "CRITICAL"})
    edge_main.audit_write("scan-2", "CLOUD_SYNCED", {"status": 200})

    with sqlite3.connect(str(isolated_db)) as conn:
        rows = conn.execute(
            "SELECT scan_id, action, details, timestamp, prev_hash, sha256_hash FROM audit_log ORDER BY id ASC"
        ).fetchall()

    assert len(rows) == 2
    assert rows[0][4] == "genesis-block"
    assert rows[1][4] == rows[0][5]
    # Recompute second hash
    d2 = json.loads(rows[1][2])
    payload = json.dumps({"scan_id": rows[1][0], "action": rows[1][1], "ts": rows[1][3], **d2}, sort_keys=True)
    expected = hashlib.sha256((payload + rows[1][4]).encode("utf-8")).hexdigest()
    assert rows[1][5] == expected


def test_gsm_modem_unconfigured_and_validation() -> None:
    """Unconfigured GSM modem must raise GsmModemError rather than faking SMS delivery."""
    client = GsmModemSmsClient(port="")
    assert not client.is_configured
    with pytest.raises(GsmModemError):
        client.send_sms("+447459025990", "CRITICAL ICH")
    with pytest.raises(ValueError):
        GsmModemSmsClient.validate_phone("invalid-number")


@pytest.mark.asyncio
async def test_batch_sync_posts_aligned_edge_sync_schema(
    isolated_db: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify sync_pending_scans_once posts exact /api/v1/edge-sync/sync schema and marks synced=1."""
    with sqlite3.connect(str(isolated_db)) as conn:
        conn.execute(
            "INSERT INTO scans (id, tenant_id, patient_mrn, accession_number, dicom_uid, modality, body_part, "
            "primary_finding, urgency, confidence, uncertainty, created_at, synced) "
            "VALUES ('s-100', 't-1', 'MRN-9', 'ACC-9', 'UID-9', 'CT', 'Head', 'ICH', 'CRITICAL', 0.91, 0.08, '2026-12-10T00:00:00Z', 0)"
        )

    captured: dict = {}

    class _FakeResp:
        status_code = 200

        def json(self):
            return {"syncedCount": 1, "skippedCount": 0, "syncedIds": ["s-100"], "skippedIds": []}

    class _FakeClient:
        def __init__(self, **_kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_args):
            return False

        async def post(self, url, json=None, headers=None):
            captured["url"] = url
            captured["json"] = json
            captured["headers"] = headers
            return _FakeResp()

    monkeypatch.setattr(edge_main, "EDGE_API_KEY", "test-key")
    monkeypatch.setattr(edge_main, "TENANT_ID", "t-1")
    monkeypatch.setattr(edge_main, "CLOUD_API", "https://api.sewaxai.health")
    monkeypatch.setattr(edge_main.httpx, "AsyncClient", _FakeClient)

    res = await edge_main.sync_pending_scans_once()
    assert res == {"synced": 1, "skipped": 0, "failed": 0}
    assert captured["url"] == "https://api.sewaxai.health/api/v1/edge-sync/sync"
    assert captured["json"]["edgeDeviceId"] == edge_main.EDGE_NODE_ID
    assert captured["json"]["scans"][0]["localId"] == "s-100"
    assert captured["json"]["scans"][0]["offlineQueued"] is True

    with sqlite3.connect(str(isolated_db)) as conn:
        synced_flag = conn.execute("SELECT synced FROM scans WHERE id='s-100'").fetchone()[0]
    assert synced_flag == 1

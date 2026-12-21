"""
Tests for the internal 2.5D study-prototype endpoint.

FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.
The endpoint is a non-validated prototype and must not emit routing decisions.
"""
from __future__ import annotations

import base64
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image

TRIAGE_DIR = Path(__file__).resolve().parents[1]
if str(TRIAGE_DIR) not in sys.path:
    sys.path.insert(0, str(TRIAGE_DIR))


def _img_b64(value: int) -> str:
    img = Image.new("L", (32, 32), color=value)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def test_study_aggregation_math() -> None:
    from study_aggregation import aggregate_study_scores

    out = aggregate_study_scores([0.1, 0.2, 0.9, 0.2])
    assert out["n_slices"] == 4
    assert out["methods"]["max_slice"]["score"] == 0.9
    assert out["methods"]["top3_mean"]["k"] == 3
    assert np.isclose(out["methods"]["top3_mean"]["score"], (0.2 + 0.9 + 0.2) / 3)
    # contiguous windows: [0.4, 0.4333, 0.4333]
    assert np.isclose(out["methods"]["consecutive_3slice_window_25d"]["score"], (0.2 + 0.9 + 0.2) / 3)
    assert out["methods"]["consecutive_3slice_window_25d"]["window_start_index"] == 1


def test_study_prototype_endpoint_is_explicitly_non_routing(client) -> None:
    resp = client.post(
        "/triage/study-prototype",
        json={
            "scan_id": "TESTSTUDY001",
            "modality": "CT",
            "body_part": "Head",
            "slices": [
                {"slice_id": "s1", "image_data": _img_b64(10)},
                {"slice_id": "s2", "image_data": _img_b64(80)},
                {"slice_id": "s3", "image_data": _img_b64(160)},
            ],
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["prototype"] is True
    assert data["not_for_clinical_use"] is True
    assert data["thresholds_locked"] is False
    assert data["routing_decision"] is None
    assert "NOT CLINICAL EVIDENCE" in data["disclaimer"]
    assert data["n_slices"] == 3
    assert len(data["per_slice"]) == 3
    agg = data["study_aggregation"]
    assert agg["n_slices"] == 3
    for key in ("max_slice", "top3_mean", "consecutive_3slice_window_25d"):
        assert key in agg["methods"]
        assert 0.0 <= float(agg["methods"][key]["score"]) <= 1.0
    # prototype may expose head-only MC / AdaBN profile state, but never routing
    if data.get("head_only_mc") is not None:
        assert data["head_only_mc"].get("not_for_routing") is True
    if data.get("safety_gates") is not None:
        assert data["safety_gates"].get("not_for_routing") is True


def test_study_v3_locked_endpoint_blocks_without_manifest(client, tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("GATE_V3_LOCK_PATH", str(tmp_path / "missing_gate_v3_lock.json"))
    # reset orchestrator lock cache for test isolation
    if "sewa_triage_main" in sys.modules:
        orch = getattr(sys.modules["sewa_triage_main"], "safety_orchestrator", None)
        if orch is not None:
            orch.lock_manifest = None
            orch.lock_state = "unlocked"
            orch.lock_reason = "no_lock_manifest"
            orch.lock_manifest_path = tmp_path / "missing_gate_v3_lock.json"
    resp = client.post(
        "/triage/study-v3-locked",
        json={
            "scan_id": "TESTSTUDY002",
            "modality": "CT",
            "body_part": "Head",
            "slices": [{"slice_id": "s1", "image_data": _img_b64(10)}],
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["thresholds_locked"] is False
    assert data["routing_decision"]["status"] == "blocked"
    assert data["routing_decision"]["route_to_review"] is True
    assert data["routing_decision"]["auto_clear"] is False
    assert "no_lock_manifest" in data["routing_decision"]["reason"]
    assert "NOT CLINICAL EVIDENCE" in data["disclaimer"]

def test_study_v3_locked_endpoint_fails_closed_when_manifest_locked_but_gates_unmeasured(client, tmp_path, monkeypatch) -> None:
    # A structurally valid lock manifest must still NOT auto-clear when measured gates are unavailable.
    lock = tmp_path / "gate_v3_lock.json"
    lock.write_text(
        '{"version":"v3-locked-test","locked_utc":"2026-12-17T00:00:00Z","manifest_sha256":"abc123",'
        '"thresholds":{"lambda_v3":0.99,"T_v3":1.0,"tau_ood_v3":9999.0,"tau_epi_v3":9999.0}}',
        encoding="utf-8",
    )
    monkeypatch.setenv("GATE_V3_LOCK_PATH", str(lock))
    if "sewa_triage_main" in sys.modules:
        orch = getattr(sys.modules["sewa_triage_main"], "safety_orchestrator", None)
        if orch is not None:
            orch.lock_manifest = None
            orch.lock_state = "unlocked"
            orch.lock_reason = "no_lock_manifest"
            orch.lock_manifest_path = lock
            # Stub a validated lock so the test exercises the fail-closed path for unmeasured gates.
            locked_info = {
                "status": "locked", "locked": True, "reason": "ok",
                "thresholds": {"lambda_v3": 0.03, "T_v3": 1.0, "tau_ood_v3": 50.0, "tau_epi_v3": 0.01},
            }
            monkeypatch.setattr(orch, "load_lock_manifest", lambda: locked_info)
            # Ensure gates are not falsely active in this unit context.
            orch.rmd.fitted = False
            orch.adabn.stats_updated = False
            orch.conformal.calibrated = False
    resp = client.post(
        "/triage/study-v3-locked",
        json={
            "scan_id": "TESTSTUDY003",
            "modality": "CT",
            "body_part": "Head",
            "slices": [{"slice_id": "s1", "image_data": _img_b64(10)}],
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["thresholds_locked"] is True
    assert data["routing_decision"]["route_to_review"] is True
    assert data["routing_decision"]["auto_clear"] is False
    assert data["routing_decision"]["requires_consultant_signoff"] is True
    reasons = data["routing_decision"].get("reasons", [])
    assert any("rmd_not_measured" in r or "adabn_not_active" in r or "head_only_mc_not_measured" in r for r in reasons)
    assert "NOT CLINICAL EVIDENCE" in data["disclaimer"]


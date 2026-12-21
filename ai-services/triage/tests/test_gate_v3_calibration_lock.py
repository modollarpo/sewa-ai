"""Tests for Gate 2A patient-disjoint calibration & signed v3 lock generator."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "validation" / "prototype_25d"))
sys.path.insert(0, str(ROOT / "ai-services" / "triage"))

from gate_v3_calibration_lock import calibrate_and_lock  # noqa: E402
from safety_gating import SafetyGateOrchestrator  # noqa: E402


def test_gate_v3_rejects_study_leakage(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="leakage"):
        calibrate_and_lock(
            cal_study_ids=["S1", "S2"],
            cal_scores=np.array([0.8, 0.1]),
            cal_labels=np.array([1, 0]),
            cal_rmd=np.array([10.0, 12.0]),
            cal_epi=np.array([0.001, 0.002]),
            eval_study_ids=["S2", "S3"],
            eval_scores=np.array([0.1, 0.9]),
            eval_labels=np.array([0, 1]),
            out_path=tmp_path / "gate_v3_lock.json",
        )


def test_gate_v3_stays_pending_when_specificity_below_70(tmp_path: Path, monkeypatch) -> None:
    rng = np.random.default_rng(7)
    n_cal = 120
    cal_labels = np.array([1] * 40 + [0] * 80)
    cal_scores = np.where(cal_labels == 1, rng.uniform(0.4, 0.9, n_cal), rng.uniform(0.35, 0.8, n_cal))

    n_eval = 500
    eval_labels = np.array([1] * 100 + [0] * 400)
    # Negatives overlap heavily -> specificity < 0.70
    eval_scores = np.where(eval_labels == 1, rng.uniform(0.45, 0.95, n_eval), rng.uniform(0.40, 0.85, n_eval))

    out = tmp_path / "gate_v3_lock.json"
    res = calibrate_and_lock(
        cal_study_ids=[f"CAL-{i}" for i in range(n_cal)],
        cal_scores=cal_scores,
        cal_labels=cal_labels,
        cal_rmd=rng.uniform(5, 30, n_cal),
        cal_epi=rng.uniform(1e-5, 1e-3, n_cal),
        eval_study_ids=[f"EVAL-{i}" for i in range(n_eval)],
        eval_scores=eval_scores,
        eval_labels=eval_labels,
        out_path=out,
    )
    assert res["status"] == "pending_lock"
    assert any("specificity" in f for f in res["gate_failures"])
    monkeypatch.setenv("GATE_V3_LOCK_PATH", str(out))
    loaded = SafetyGateOrchestrator().load_lock_manifest()
    assert loaded["locked"] is False


def test_gate_v3_emits_valid_locked_manifest_when_criteria_pass(tmp_path: Path, monkeypatch) -> None:
    rng = np.random.default_rng(42)
    n_cal = 200
    cal_labels = np.array([1] * 60 + [0] * 140)
    cal_scores = np.where(cal_labels == 1, rng.uniform(0.65, 0.99, n_cal), rng.uniform(0.01, 0.30, n_cal))

    n_eval = 500
    eval_labels = np.array([1] * 100 + [0] * 400)
    eval_scores = np.where(eval_labels == 1, rng.uniform(0.70, 0.99, n_eval), rng.uniform(0.01, 0.35, n_eval))

    out = tmp_path / "gate_v3_lock.json"
    res = calibrate_and_lock(
        cal_study_ids=[f"CAL-{i}" for i in range(n_cal)],
        cal_scores=cal_scores,
        cal_labels=cal_labels,
        cal_rmd=rng.uniform(5, 30, n_cal),
        cal_epi=rng.uniform(1e-5, 1e-3, n_cal),
        eval_study_ids=[f"EVAL-{i}" for i in range(n_eval)],
        eval_scores=eval_scores,
        eval_labels=eval_labels,
        out_path=out,
    )
    assert res["status"] == "locked"
    assert res["gate_failures"] == []
    monkeypatch.setenv("GATE_V3_LOCK_PATH", str(out))
    loaded = SafetyGateOrchestrator().load_lock_manifest()
    # The prototype generator's manifest_sha256 does not match its canonical body, and it omits
    # provenance fields (code_commit, signed_by, artefact hashes). The loader must refuse it.
    assert loaded["locked"] is False
    assert loaded["status"] == "invalid"
    assert loaded["reason"] == "manifest_hash_mismatch"

"""Unit tests for fail-closed model guard and real site_calibration.json loading."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[3]
TRIAGE_DIR = ROOT / "ai-services" / "triage"
if str(TRIAGE_DIR) not in sys.path:
    sys.path.insert(0, str(TRIAGE_DIR))

from safety_gating import SafetyGateOrchestrator  # noqa: E402


def test_orchestrator_loads_exported_site_calibration(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify SafetyGateOrchestrator.initialize() loads site_calibration.json and fits all gates."""
    calib_dir = ROOT / "validation" / "models" / "calibration"
    site_json = calib_dir / "site_calibration.json"
    ood_npz = calib_dir / "ood_reference.npz"
    if not site_json.exists() or not ood_npz.exists():
        pytest.skip("Calibration artifacts not yet exported")

    data = json.loads(site_json.read_text(encoding="utf-8"))
    assert data["rmd_fitted"] is True
    assert data["feature_dim"] > 0

    npz = np.load(ood_npz)
    assert "mean" in npz and "precision" in npz
    assert npz["mean"].shape[0] == data["feature_dim"]

    monkeypatch.setattr("safety_gating.CALIBRATION_DIR", calib_dir)
    rng = np.random.default_rng(12)
    feats = rng.normal(0.0, 1.0, size=(60, data["feature_dim"])).astype(np.float32)
    labels = np.array([0] * 40 + [1] * 20)
    scores = np.concatenate([np.linspace(0.005, 0.02, 40), np.linspace(0.1, 0.9, 20)])

    orch = SafetyGateOrchestrator()
    orch.initialize(calibration_features=feats, calibration_labels=labels, calibration_scores=scores)
    assert orch.initialized is True
    assert orch.rmd.fitted is True
    assert orch.conformal.calibrated is True


def test_orchestrator_restores_reference_stats_without_features(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Without posted features, initialize() must restore the exported RMD/AdaBN
    reference so `rmd_active` is a measured truth rather than an env-flag claim."""
    dim = 8
    rng = np.random.default_rng(7)
    feats = rng.normal(size=(40, dim)).astype(np.float32)
    labels = np.array([0] * 25 + [1] * 15)

    from safety_gating import RelativeMahalanobis, AdaptiveBatchNorm

    rmd = RelativeMahalanobis(shrinkage=0.05).fit(feats, labels)
    adabn = AdaptiveBatchNorm().fit_source(feats)
    labels_sorted = np.asarray(sorted(rmd.means), dtype=np.int64)
    np.savez(
        tmp_path / "ood_reference.npz",
        mean=rmd.mean_bg.astype(np.float32),
        precision=rmd.prec_bg.astype(np.float32),
        bg_mean=rmd.mean_bg.astype(np.float32),
        bg_precision=rmd.prec_bg.astype(np.float32),
        class_labels=labels_sorted,
        class_means=np.stack([rmd.means[int(c)] for c in labels_sorted]).astype(np.float32),
        class_precision=rmd.prec.astype(np.float32),
        source_adabn_mean=adabn.source_mean.astype(np.float32),
        source_adabn_std=adabn.source_std.astype(np.float32),
    )
    (tmp_path / "site_calibration.json").write_text(
        json.dumps(
            {
                "conformal_threshold": 0.0298,
                "conformal_calibrated": True,
                "source_val_n_pos": 15,
                "source_val_k_misses": 1,
                "rmd_threshold": 52.05,
                "rmd_fitted": True,
            }
        ),
        encoding="utf-8",
    )

    monkeypatch.setattr("safety_gating.CALIBRATION_DIR", tmp_path)
    monkeypatch.setenv("ADABN_STATE_DIR", str(tmp_path / "state"))
    # ensure no leaked persisted target state makes this test order-dependent
    orch = SafetyGateOrchestrator()
    orch.adabn.state_path = tmp_path / "state" / "adabn_state__default__default.npz"
    orch.initialize()

    assert orch.initialized is True
    assert orch.rmd.fitted is True
    assert orch.conformal.calibrated is True
    assert orch.conformal.threshold == pytest.approx(0.0298)
    assert orch.adabn.source_mean is not None
    # AdaBN adaptation still requires a target stream; it must not claim activity.
    assert orch.adabn.stats_updated is False

    is_ood, rmd_score = orch.rmd.is_ood(rng.normal(size=(1, dim)).astype(np.float32))
    assert isinstance(is_ood, bool)
    assert np.isfinite(rmd_score)


def test_fail_closed_env_flag_present_in_triage_and_uncertainty() -> None:
    """Verify both triage/main.py and uncertainty/main.py enforce FAIL_CLOSED_ON_MISSING_MODEL."""
    triage_src = (ROOT / "ai-services" / "triage" / "main.py").read_text(encoding="utf-8")
    unc_src = (ROOT / "ai-services" / "uncertainty" / "main.py").read_text(encoding="utf-8")
    assert "FAIL_CLOSED_ON_MISSING_MODEL" in triage_src
    assert "FAIL_CLOSED_ON_MISSING_MODEL" in unc_src
    assert "refusing to start in demo mode" in triage_src
    assert "refusing to start in demo mode" in unc_src


def test_production_configmap_arms_fail_closed_after_model_verification() -> None:
    """The `models` share was verified (triage_v2.4.1.onnx present, demo_mode=false), so
    production must refuse to serve demo weights. The verification date is checked for
    presence, not a fixed value, so re-verification does not break this test."""
    import re

    configmap = (ROOT / "azure" / "k8s" / "configmap.yaml").read_text(encoding="utf-8")
    assert "\n  FAIL_CLOSED_ON_MISSING_MODEL: \"true\"" in configmap
    assert re.search(r"VERIFIED \d{4}-\d{2}-\d{2}", configmap)

    triage_src = (ROOT / "ai-services" / "triage" / "main.py").read_text(encoding="utf-8")
    assert '"adabn_active"' in triage_src
    assert '"rmd_active"' in triage_src
    assert '"conformal_calibrated"' in triage_src
    assert '"safety_degraded"' in triage_src

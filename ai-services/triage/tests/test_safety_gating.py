"""Unit tests for ai-services/triage/safety_gating.py (AdaBN, RMD, Conformal)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

TRIAGE_DIR = Path(__file__).resolve().parents[1]
if str(TRIAGE_DIR) not in sys.path:
    sys.path.insert(0, str(TRIAGE_DIR))

from safety_gating import AdaptiveBatchNorm, ConformalRiskControl, RelativeMahalanobis, SafetyGateOrchestrator  # noqa: E402


def test_adabn_realigns_shifted_target_features() -> None:
    """AdaBN warmup + adapt must shift target-domain features back toward source distribution."""
    rng = np.random.default_rng(7)
    source = rng.normal(loc=0.0, scale=1.0, size=(200, 16)).astype(np.float32)
    target = rng.normal(loc=4.5, scale=2.5, size=(200, 16)).astype(np.float32)

    adabn = AdaptiveBatchNorm()
    adabn.fit_source(source)
    adabn.warmup(features_batch=target)
    adapted = adabn.adapt(target)

    assert adabn.stats_updated is True
    assert not np.allclose(adapted, target)
    assert np.abs(np.mean(adapted) - np.mean(source)) < 0.25
    assert np.abs(np.std(adapted) - np.std(source)) < 0.25


def test_conformal_calibrate_bates_finite_sample_bound() -> None:
    """Verify Bates et al. (2021) finite-sample bound for n_pos=40, alpha=0.05."""
    pos_scores = np.linspace(0.05, 0.95, 40)
    neg_scores = np.linspace(0.001, 0.04, 60)
    scores = np.concatenate([pos_scores, neg_scores])
    labels = np.concatenate([np.ones(40, dtype=int), np.zeros(60, dtype=int)])

    crc = ConformalRiskControl()
    crc.threshold = 0.5  # high initial cap so calibrated supremum governs
    crc.calibrate(scores, labels, alpha=0.05)

    assert crc.calibrated is True
    assert crc.n_cal_pos == 40
    # k_misses=1 yields (40/41)*(1/40) + 1/41 = 2/41 = 0.04878 <= 0.05; k=2 yields 3/41 = 0.073 > 0.05
    assert crc.k_misses == 1
    assert np.isclose(crc.threshold_supremum, pos_scores[1])


def test_safety_orchestrator_end_to_end_routing() -> None:
    """Orchestrator must run AdaBN -> RMD -> Conformal and escalate OOD or high-score inputs."""
    rng = np.random.default_rng(42)
    f_neg = rng.normal(0.0, 1.0, size=(80, 8))
    f_pos = rng.normal(2.0, 1.0, size=(40, 8))
    feats = np.vstack([f_neg, f_pos])
    labels = np.array([0] * 80 + [1] * 40)

    orch = SafetyGateOrchestrator()
    orch.adabn.fit_source(feats)
    orch.adabn.warmup(features_batch=feats)
    orch.rmd.fit(feats, labels)
    orch.rmd.threshold = 15.0
    orch.conformal.threshold = 0.03

    # In-distribution & low score -> auto_clear
    res_in = orch.process(f_neg[0:1], score=0.01)
    assert res_in["adabn_applied"] is True
    assert res_in["conformal"]["rmd_threshold"] == 15.0
    assert res_in["conformal"]["auto_clear"] is True

    # Far OOD & low score -> must escalate
    ood_sample = np.full((1, 8), 25.0)
    res_ood = orch.process(ood_sample, score=0.01)
    assert res_ood["rmd"]["is_ood"] is True
    assert res_ood["conformal"]["auto_clear"] is False
    assert res_ood["conformal"]["route_to_review"] is True

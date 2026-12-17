from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

TRIAGE_DIR = Path(__file__).resolve().parents[1]
if str(TRIAGE_DIR) not in sys.path:
    sys.path.insert(0, str(TRIAGE_DIR))

from feature_extractor import FeatureExtractor  # noqa: E402
from safety_gating import AdaptiveBatchNorm, SafetyGateOrchestrator, RelativeMahalanobis  # noqa: E402


def test_feature_extractor_missing_model_is_unavailable() -> None:
    fe = FeatureExtractor()
    ok = fe.load('C:/definitely/missing.onnx')
    assert ok is False
    emb, status = fe.extract_with_status(np.zeros((1, 3, 224, 224), dtype=np.float32))
    assert emb is None
    assert status in {'model_missing', 'not_loaded', 'onnxruntime_unavailable'}


def test_safety_orchestrator_fails_closed_on_feature_dim_mismatch() -> None:
    rng = np.random.default_rng(0)
    feats = rng.normal(size=(60, 8)).astype(np.float32)
    labels = np.array([0] * 40 + [1] * 20)
    orch = SafetyGateOrchestrator()
    orch.adabn.fit_source(feats)
    orch.adabn.warmup(features_batch=feats)
    orch.rmd.fit(feats, labels)
    orch.conformal.threshold = 0.03

    res = orch.process(np.zeros((1, 16), dtype=np.float32), score=0.01)
    assert res['degraded'] is True
    assert res['conformal']['route_to_review'] is True
    assert res['conformal']['auto_clear'] is False
    assert any('feature_dim_mismatch' in r for r in res['conformal']['escalation_reason'])


def test_adabn_state_persists_and_restores(tmp_path: Path) -> None:
    rng = np.random.default_rng(1)
    source = rng.normal(0, 1, size=(32, 8)).astype(np.float32)
    target = rng.normal(2, 1.5, size=(16, 8)).astype(np.float32)

    adabn = AdaptiveBatchNorm()
    adabn.state_path = tmp_path / 'adabn_state.npz'
    adabn.min_samples = 8
    adabn.fit_source(source)
    adabn.warmup(features_batch=target[:8])
    assert adabn.stats_updated is True
    assert adabn.n_samples_seen == 8
    assert (tmp_path / 'adabn_state.npz').exists()

    restored = AdaptiveBatchNorm()
    restored.state_path = tmp_path / 'adabn_state.npz'
    restored.min_samples = 8
    loaded = restored.load_state()
    assert loaded is True
    assert restored.stats_updated is True
    assert restored.n_samples_seen == 8
    assert np.allclose(restored.target_mean, adabn.target_mean)

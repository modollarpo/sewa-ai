from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

TRIAGE_DIR = Path(__file__).resolve().parents[1]
if str(TRIAGE_DIR) not in sys.path:
    sys.path.insert(0, str(TRIAGE_DIR))

from feature_extractor import FeatureExtractor  # noqa: E402


def test_feature_extractor_returns_real_deterministic_embedding() -> None:
    demo = Path(__file__).resolve().parents[3] / '.model-cache' / 'triage_demo.onnx'
    if not demo.exists():
        # CI/local fallback: skip when demo model is absent.
        import pytest
        pytest.skip('demo onnx not present')

    fe = FeatureExtractor()
    ok = fe.load(str(demo))
    assert ok is True
    assert fe.status == 'ready'
    assert fe.embedding_output_name

    x = np.zeros((1, 3, 224, 224), dtype=np.float32)
    emb1, status1 = fe.extract_with_status(x)
    emb2, status2 = fe.extract_with_status(x)

    assert status1 == 'ok'
    assert status2 == 'ok'
    assert emb1 is not None and emb2 is not None
    assert emb1.shape == emb2.shape
    assert emb1.ndim == 2 and emb1.shape[0] == 1
    assert np.all(np.isfinite(emb1))
    assert np.allclose(emb1, emb2)
    assert fe.info()['feature_dim'] == emb1.shape[1]


def test_feature_extractor_never_returns_random_when_unavailable() -> None:
    fe = FeatureExtractor()
    fe.enabled = False
    emb, status = fe.extract_with_status(np.zeros((1, 3, 224, 224), dtype=np.float32))
    assert emb is None
    assert status == 'disabled'

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

TRIAGE_DIR = Path(__file__).resolve().parents[1]
if str(TRIAGE_DIR) not in sys.path:
    sys.path.insert(0, str(TRIAGE_DIR))

from safety_gating import AdaptiveBatchNorm  # noqa: E402


def test_adabn_profile_state_isolated_and_persisted(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv('ADABN_STATE_DIR', str(tmp_path))
    rng = np.random.default_rng(7)
    source = rng.normal(0, 1, size=(32, 8)).astype(np.float32)
    site_a = rng.normal(1.0, 1.0, size=(8, 8)).astype(np.float32)
    site_b = rng.normal(-2.0, 0.5, size=(8, 8)).astype(np.float32)

    adabn = AdaptiveBatchNorm()
    adabn.min_samples = 4
    adabn.fit_source(source)

    adabn.set_profile("site-a", "scanner-1")
    adabn.warmup(features_batch=site_a)
    assert adabn.stats_updated is True
    a_mean = adabn.target_mean.copy()
    a_path = adabn.state_path
    assert a_path.exists()
    assert "site-a__scanner-1" in a_path.name

    adabn.set_profile("site-b", "scanner-2")
    assert adabn.stats_updated is False  # unseen profile must not inherit A
    assert adabn.n_samples_seen == 0
    adabn.warmup(features_batch=site_b)
    assert adabn.stats_updated is True
    b_path = adabn.state_path
    assert b_path.exists()
    assert b_path != a_path
    assert not np.allclose(adabn.target_mean, a_mean)

    # Switch back to A restores persisted state
    adabn.set_profile("site-a", "scanner-1")
    assert adabn.stats_updated is True
    assert np.allclose(adabn.target_mean, a_mean)

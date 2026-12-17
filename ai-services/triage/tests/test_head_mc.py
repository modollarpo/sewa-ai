from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

TRIAGE_DIR = Path(__file__).resolve().parents[1]
if str(TRIAGE_DIR) not in sys.path:
    sys.path.insert(0, str(TRIAGE_DIR))

from head_mc import HeadOnlyMC  # noqa: E402


def test_head_mc_missing_checkpoint_is_explicit(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("TRIAGE_PT_MODEL", str(tmp_path / "missing.pt"))
    mc = HeadOnlyMC()
    ok = mc.load(num_classes=2, embedding_dim=8)
    assert ok is False
    assert mc.status == "checkpoint_missing"
    out = mc.predict(np.zeros((1, 8), dtype=np.float32), passes=10)
    assert out["status"] == "checkpoint_missing"
    assert out["measured"] is False


def test_head_mc_dim_mismatch_fails_closed() -> None:
    try:
        import torch
        import torch.nn as nn
    except Exception:
        return
    mc = HeadOnlyMC()
    mc._torch = torch
    mc._head = nn.Sequential(nn.Dropout(0.2), nn.Linear(4, 1))
    mc.embedding_dim = 4
    mc.num_classes = 1
    mc.status = "ready"
    out = mc.predict(np.zeros((1, 8), dtype=np.float32), passes=5)
    assert out["status"] == "embedding_dim_mismatch"
    assert out["measured"] is False
    assert out["expected_dim"] == 4
    assert out["got_dim"] == 8

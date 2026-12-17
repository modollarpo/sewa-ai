import os
import sys
import tempfile

# conftest.py owns MODEL_CACHE + the shared TestClient, so this test just
# reuses the fixture. Kept self-contained for backwards compatibility.
os.environ.setdefault("MODEL_CACHE", tempfile.mkdtemp(prefix="sewa_unc_models_"))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient


def test_health_ok(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert "status" in r.json()


def test_ood_reference_resolves_from_calibration_dir(svc, tmp_path, monkeypatch):
    """The exported reference lives under /models/calibration, not /models root."""
    import numpy as np

    calib = tmp_path / "calibration"
    calib.mkdir()
    ref = calib / "ood_reference.npz"
    np.savez(
        ref,
        mean=np.zeros(8, dtype=np.float32),
        precision=np.eye(8, dtype=np.float32),
    )

    monkeypatch.setattr(
        svc,
        "OOD_REFERENCE_CANDIDATES",
        [tmp_path / "ood_reference.npz", ref],
    )
    assert svc.resolve_ood_reference() == ref

    monkeypatch.setattr(svc, "OOD_ENABLED", True)
    svc._load_ood_reference()
    assert svc.OOD_MEAN is not None and svc.OOD_MEAN.shape == (8,)
    assert svc.OOD_PREC is not None and svc.OOD_PREC.shape == (8, 8)

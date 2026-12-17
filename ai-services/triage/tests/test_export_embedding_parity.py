"""Gate 2A M1 parity: ONNX export exposes the 1280-d embedding used by calibration.

FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.

Loads modules by explicit file path: both triage and uncertainty define
``model.py`` / ``main.py`` and pytest may collect them in one process.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[3]
TRIAGE_DIR = Path(__file__).resolve().parents[1]


def _load_unique(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


onnx = pytest.importorskip("onnx")
pytest.importorskip("torch")
pytest.importorskip("torchvision")

feature_extractor = _load_unique("sewa_triage_fe_for_export", TRIAGE_DIR / "feature_extractor.py")
model_mod = _load_unique("sewa_triage_model_for_export", TRIAGE_DIR / "model.py")
cpu_engine = _load_unique("sewa_cpu_engine_for_export", ROOT / "ai-services" / "shared" / "cpu_inference_engine.py")


def test_exported_embedding_matches_calibration_dim(tmp_path: Path) -> None:
    calib_path = ROOT / "validation" / "models" / "calibration" / "site_calibration.json"
    if not calib_path.exists():
        pytest.skip("site_calibration.json not present in workspace (untracked calibration artifact)")
    calib = json.loads(calib_path.read_text())
    expected_dim = int(calib["feature_dim"])
    assert expected_dim == 1280

    model = model_mod.SEWATriageModel(num_classes=14, pretrained=False)
    model.eval()
    out = tmp_path / "triage_parity.onnx"
    cpu_engine.export_pytorch_to_onnx(model, str(out), input_shape=(1, 3, 224, 224), opset=17)

    graph_outputs = [o.name for o in onnx.load(str(out)).graph.output]
    assert "logits" in graph_outputs
    assert "embedding" in graph_outputs

    fe = feature_extractor.FeatureExtractor()
    assert fe.load(str(out)) is True
    assert fe.status == "ready"
    assert fe.embedding_output_name == "embedding"
    assert fe.feature_dim == expected_dim

    x = np.zeros((1, 3, 224, 224), dtype=np.float32)
    emb1, status1 = fe.extract_with_status(x)
    emb2, _status2 = fe.extract_with_status(x)
    assert status1 == "ok"
    assert emb1 is not None and emb2 is not None
    assert emb1.shape == (1, expected_dim)
    assert np.all(np.isfinite(emb1))
    assert np.allclose(emb1, emb2)  # deterministic for fixed input + model

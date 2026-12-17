"""
SEWA XAI — ai-services/triage/feature_extractor.py
Extract penultimate features from ONNX model for RMD/AdaBN
"""
from __future__ import annotations

import os
import logging
from pathlib import Path
from typing import Optional

import numpy as np

logger = logging.getLogger("sewa-triage-features")

try:
    import onnxruntime as ort
    ORT_AVAILABLE = True
except Exception:
    ORT_AVAILABLE = False


_EMBED_OUTPUT_NAMES = ("embedding", "penultimate", "features", "pooled_features", "gap")
_CLASSIFIER_OPS = {"Gemm", "MatMul"}

try:
    import onnx
    from onnx import helper
    ONNX_AVAILABLE = True
except Exception:
    onnx = None  # type: ignore
    helper = None  # type: ignore
    ONNX_AVAILABLE = False


class FeatureExtractor:
    def __init__(self, model_path: str = None):
        self.model_path = model_path
        self.session = None
        self.feature_dim = 0
        self.enabled = os.getenv("ENABLE_FEATURE_EXTRACTION", "true").lower() == "true"
        self.embedding_output_name = None
        self.status = "not_loaded"
        self.last_error = None

    def load(self, model_path: str) -> bool:
        """Load an ONNX session that can return a real penultimate embedding."""
        self.session = None
        self.embedding_output_name = None
        self.feature_dim = 0
        self.last_error = None
        self.model_path = model_path
        if not self.enabled:
            self.status = "disabled"
            return False
        if not ORT_AVAILABLE:
            self.status = "onnxruntime_unavailable"
            self.last_error = "onnxruntime not installed"
            return False
        if not Path(model_path).exists():
            self.status = "model_missing"
            self.last_error = f"model not found: {model_path}"
            return False
        try:
            base = ort.InferenceSession(model_path, providers=["CPUExecutionProvider"])
            out_names = [o.name for o in base.get_outputs()]
            for name in out_names:
                if name.lower() in _EMBED_OUTPUT_NAMES:
                    self.session = base
                    self.embedding_output_name = name
                    self.feature_dim = self._infer_dim(base, name)
                    self.status = "ready"
                    logger.info("Feature extractor using explicit output %s (dim=%s)", name, self.feature_dim)
                    return True
            if not ONNX_AVAILABLE:
                self.status = "onnx_unavailable_for_graph_augmentation"
                self.last_error = "onnx package not installed; cannot expose intermediate embedding"
                logger.warning(self.last_error)
                return False
            model = onnx.load(model_path)
            embed_name = self._find_penultimate_tensor(model)
            if not embed_name:
                self.status = "no_penultimate_tensor"
                self.last_error = "could not locate a pre-classifier embedding tensor"
                logger.warning("Feature extractor: %s", self.last_error)
                return False
            if embed_name not in out_names:
                vi = self._value_info(model, embed_name)
                if vi is not None:
                    model.graph.output.append(vi)
                else:
                    model.graph.output.append(helper.make_empty_tensor_value_info(embed_name))
            self.session = ort.InferenceSession(model.SerializeToString(), providers=["CPUExecutionProvider"])
            self.embedding_output_name = embed_name
            self.feature_dim = self._infer_dim(self.session, embed_name)
            self.status = "ready"
            logger.info("Feature extractor exposing intermediate '%s' (dim=%s)", embed_name, self.feature_dim)
            return True
        except Exception as e:
            self.session = None
            self.embedding_output_name = None
            self.status = "load_failed"
            self.last_error = str(e)
            logger.warning("Feature extractor init failed: %s", e)
            return False

    def _value_info(self, model, name: str):
        for vi in list(model.graph.value_info) + list(model.graph.output) + list(model.graph.input):
            if vi.name == name:
                return vi
        return None

    def _find_penultimate_tensor(self, model) -> str | None:
        """Find the calibration-compatible embedding tensor feeding the classifier.

        Preference order:
        1) A named embedding-like graph value (explicit export contract).
        2) Input to the FIRST classifier Gemm/MatMul in graph order - for a
           EfficientNet-B0 + head export this is the 1280-d pooled vector, which
           matches the RMD/AdaBN calibration artefacts.
        3) A Flatten output feeding a classifier.
        4) Input to the final classifier node producing logits (legacy fallback).
        """
        graph = model.graph
        out_names = {o.name for o in graph.output}
        nodes = list(graph.node)

        for vi in list(graph.value_info):
            name = (vi.name or "").lower()
            if any(k in name for k in ("embedding", "penultimate", "pooled", "global_average_pool", "avgpool")):
                return vi.name

        for node in nodes:
            if node.op_type in _CLASSIFIER_OPS and node.input:
                cand = node.input[0]
                if cand and cand not in out_names:
                    return cand

        for node in nodes:
            if node.op_type == "Flatten" and node.output:
                return node.output[0]

        for node in reversed(nodes):
            if node.op_type in _CLASSIFIER_OPS and any(o in out_names for o in node.output):
                if node.input:
                    cand = node.input[0]
                    if cand:
                        return cand
        return None

    def _infer_dim(self, session, output_name: str) -> int:
        for o in session.get_outputs():
            if o.name == output_name:
                shape = list(o.shape)
                if len(shape) == 2 and isinstance(shape[1], int) and shape[1] > 0:
                    return int(shape[1])
                if len(shape) == 1 and isinstance(shape[0], int) and shape[0] > 0:
                    return int(shape[0])
        return 0

    def extract_with_status(self, input_arr: np.ndarray):
        """Return (embedding, status). Embedding is None when unavailable."""
        if not self.enabled:
            return None, "disabled"
        if self.session is None or not self.embedding_output_name:
            return None, self.status or "not_loaded"
        try:
            input_name = self.session.get_inputs()[0].name
            arr = np.asarray(input_arr, dtype=np.float32)
            if arr.ndim == 3:
                arr = arr[None, ...]
            outputs = self.session.run([self.embedding_output_name], {input_name: arr})
            emb = np.asarray(outputs[0], dtype=np.float32)
            if emb.ndim > 2:
                emb = emb.reshape(emb.shape[0], -1)
            if emb.ndim == 1:
                emb = emb[None, :]
            if not np.all(np.isfinite(emb)):
                return None, "non_finite_embedding"
            if self.feature_dim == 0:
                self.feature_dim = int(emb.shape[1])
            return emb.astype(np.float32), "ok"
        except Exception as e:
            self.last_error = str(e)
            logger.debug("Feature extraction failed: %s", e)
            return None, f"extract_failed:{e.__class__.__name__}"

    def extract(self, input_arr: np.ndarray):
        """Backward-compatible API: returns embedding or None (never random)."""
        emb, _status = self.extract_with_status(input_arr)
        return emb

    def info(self) -> dict:
        return {
            "enabled": self.enabled,
            "status": self.status,
            "embedding_output": self.embedding_output_name,
            "feature_dim": self.feature_dim,
            "model_path": self.model_path,
            "last_error": self.last_error,
        }


feature_extractor = FeatureExtractor()

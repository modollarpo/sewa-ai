"""
SEWA XAI - ai-services/triage/head_mc.py

Head-only Monte Carlo dropout for the v3 prototype path.

FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.
NOT VALIDATED FOR CLINICAL USE. NOT FOR ROUTING.

This samples the classification head only (backbone frozen / embedding fixed).
It must not be represented as a measured epistemic value when unavailable.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, Optional

import numpy as np


class HeadOnlyMC:
    def __init__(self) -> None:
        self.enabled = os.getenv("ENABLE_HEAD_ONLY_MC", "true").lower() == "true"
        self.model_cache = Path(os.getenv("MODEL_CACHE", "/models"))
        self.version = os.getenv("MODEL_VERSION", "v2.4.1")
        self.status = "not_loaded"
        self.last_error: Optional[str] = None
        self.num_classes: Optional[int] = None
        self.embedding_dim: Optional[int] = None
        self._head = None
        self._torch = None

    def _checkpoint_path(self) -> Path:
        explicit = os.getenv("TRIAGE_PT_MODEL")
        if explicit:
            return Path(explicit)
        return self.model_cache / f"triage_{self.version}.pt"

    def load(self, num_classes: int, embedding_dim: int = 1280) -> bool:
        if not self.enabled:
            self.status = "disabled"
            return False
        try:
            import torch
            import torch.nn as nn
        except Exception as e:
            self.status = "torch_unavailable"
            self.last_error = str(e)
            return False

        ckpt = self._checkpoint_path()
        if not ckpt.exists():
            self.status = "checkpoint_missing"
            self.last_error = f"missing:{ckpt}"
            return False

        try:
            head = nn.Sequential(
                nn.Dropout(p=0.3, inplace=False),
                nn.Linear(embedding_dim, 512),
                nn.ReLU(inplace=True),
                nn.Dropout(p=0.2, inplace=False),
                nn.Linear(512, num_classes),
            )
            state = torch.load(str(ckpt), map_location="cpu", weights_only=True)
            if isinstance(state, dict) and "state_dict" in state:
                state = state["state_dict"]
            if isinstance(state, dict):
                state = {str(k).replace("module.", ""): v for k, v in state.items()}
                # Accept full-model checkpoints by extracting classifier.* keys.
                prefix = "backbone.classifier."
                head_state = {}
                for k, v in state.items():
                    if k.startswith(prefix):
                        head_state[k[len(prefix):]] = v
                if head_state:
                    head.load_state_dict(head_state, strict=False)
                else:
                    # Maybe checkpoint is head-only
                    head.load_state_dict(state, strict=False)
            head.eval()
            for p in head.parameters():
                p.requires_grad_(False)
            self._head = head
            self._torch = torch
            self.num_classes = int(num_classes)
            self.embedding_dim = int(embedding_dim)
            self.status = "ready"
            self.last_error = None
            return True
        except Exception as e:
            self.status = "load_failed"
            self.last_error = f"{e.__class__.__name__}:{e}"
            self._head = None
            self._torch = None
            return False

    def info(self) -> Dict[str, Any]:
        return {
            "enabled": self.enabled,
            "status": self.status,
            "num_classes": self.num_classes,
            "embedding_dim": self.embedding_dim,
            "checkpoint": str(self._checkpoint_path()),
            "last_error": self.last_error,
            "prototype_only": True,
            "not_for_routing": True,
        }

    def predict(self, embedding: np.ndarray, passes: int = 10) -> Dict[str, Any]:
        passes = max(1, min(int(passes), 64))
        if not self.enabled:
            return {"status": "disabled", "measured": False, "passes": passes}
        if self._head is None or self._torch is None:
            return {"status": self.status, "measured": False, "passes": passes, "error": self.last_error}

        torch = self._torch
        emb = np.asarray(embedding, dtype=np.float32)
        if emb.ndim == 1:
            emb = emb[None, :]
        if emb.ndim != 2:
            return {"status": "bad_embedding_shape", "measured": False, "passes": passes}
        if self.embedding_dim and emb.shape[1] != self.embedding_dim:
            return {
                "status": "embedding_dim_mismatch",
                "measured": False,
                "passes": passes,
                "expected_dim": self.embedding_dim,
                "got_dim": int(emb.shape[1]),
            }

        x = torch.from_numpy(emb.astype(np.float32))
        # Head-only MC: backbone frozen/fixed; only classifier dropout is stochastic.
        self._head.eval()
        for m in self._head.modules():
            if isinstance(m, torch.nn.Dropout):
                m.train()

        preds = []
        with torch.no_grad():
            for _ in range(passes):
                logits = self._head(x)
                probs = torch.softmax(logits, dim=1)[0].cpu().numpy().astype(np.float64)
                preds.append(probs)
        arr = np.stack(preds, axis=0)
        mean = arr.mean(axis=0)
        std = arr.std(axis=0)
        eps = 1e-8
        epistemic = float(np.mean(std))
        aleatoric = float(-np.sum(mean * np.log(mean + eps)))
        total = float(min(1.0, epistemic + aleatoric * 0.3))
        return {
            "status": "ok",
            "measured": True,
            "passes": passes,
            "head_only": True,
            "backbone_frozen": True,
            "mc_method": "head-only-mc-dropout-torch",
            "epistemic_variance_proxy": round(epistemic, 6),
            "aleatoric_entropy": round(aleatoric, 6),
            "total_uncertainty": round(total, 6),
            "mean_top1_probability": round(float(np.max(mean)), 6),
            "top1_index": int(np.argmax(mean)),
            "not_for_routing": True,
        }


head_only_mc = HeadOnlyMC()

"""
SEWA XAI - ai-services/triage/study_aggregation.py

Study-level 2.5D aggregation helpers for the v3 prototype endpoint.

FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.
NOT VALIDATED FOR CLINICAL USE. NOT FOR ROUTING. THRESHOLDS v3-LOCKED-TBD.
"""
from __future__ import annotations

from typing import Any, Dict, List

import numpy as np


def _safe_float(v: float) -> float:
    v = float(v)
    if not np.isfinite(v):
        return 0.0
    return v


def aggregate_study_scores(slice_scores: List[float]) -> Dict[str, Any]:
    """Compute descriptive study-level aggregations from per-slice positive scores.

    Supported methods are transparent and non-validated:
    - max_slice
    - top3_mean
    - consecutive_3slice_window_25d (max of contiguous 3-slice means)

    No thresholding/routing is performed here.
    """
    probs = np.asarray([_safe_float(s) for s in slice_scores], dtype=np.float64)
    if probs.size == 0:
        return {
            "n_slices": 0,
            "methods": {},
            "note": "No slice scores provided.",
        }

    k = min(3, int(probs.size))
    top3 = float(np.mean(np.sort(probs)[-k:]))
    if probs.size >= 3:
        win = np.convolve(probs, np.ones(3, dtype=np.float64) / 3.0, mode="valid")
        win3 = float(np.max(win))
        win3_index = int(np.argmax(win))
    else:
        win3 = float(np.mean(probs))
        win3_index = 0

    return {
        "n_slices": int(probs.size),
        "methods": {
            "max_slice": {
                "score": float(np.max(probs)),
                "slice_index": int(np.argmax(probs)),
            },
            "top3_mean": {
                "score": top3,
                "k": k,
            },
            "consecutive_3slice_window_25d": {
                "score": win3,
                "window_start_index": win3_index,
                "window_size": 3 if probs.size >= 3 else int(probs.size),
            },
        },
        "note": (
            "Descriptive prototype aggregation only. No v3 threshold is locked; "
            "do not use for clinical routing or auto-clearance."
        ),
    }

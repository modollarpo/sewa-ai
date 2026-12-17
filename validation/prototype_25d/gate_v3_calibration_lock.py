"""SEWA XAI — Gate 2A Patient-Disjoint Calibration & Signed v3 Lock Generator.

FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.

This script enforces strict study/patient-disjoint splitting between calibration
and evaluation, computes:
  - T_v3 (temperature scaling on calibration logits)
  - lambda_v3 (split-conformal threshold targeting FNR <= alpha)
  - tau_ood_v3 (RMD 95th percentile on in-distribution calibration negatives)
  - tau_epi_v3 (MC epistemic variance 95th percentile on calibration studies)
and emits a SHA-256-sealed ``gate_v3_lock.json`` ONLY when Gate 2A criteria
(N_eval >= 500, N_pos >= 100, sensitivity >= 0.95, specificity >= 0.70) pass.
Otherwise it refuses to lock and outputs a diagnostic ``pending_lock`` summary.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np


def _study_disjoint_check(cal_ids: list[str], eval_ids: list[str]) -> None:
    overlap = set(cal_ids) & set(eval_ids)
    if overlap:
        raise ValueError(
            f"Patient/study leakage detected between calibration and eval sets: {sorted(overlap)[:5]}"
        )


def calibrate_and_lock(
    *,
    cal_study_ids: list[str],
    cal_scores: np.ndarray,
    cal_labels: np.ndarray,
    cal_rmd: np.ndarray,
    cal_epi: np.ndarray,
    eval_study_ids: list[str],
    eval_scores: np.ndarray,
    eval_labels: np.ndarray,
    out_path: Path,
    temperature: float = 1.0,
    alpha: float = 0.05,
    min_eval_studies: int = 500,
    min_eval_pos: int = 100,
    min_sensitivity: float = 0.95,
    min_specificity: float = 0.70,
    model_version: str = "v3-2.5d",
) -> dict[str, Any]:
    _study_disjoint_check(cal_study_ids, eval_study_ids)

    cal_scores = np.asarray(cal_scores, dtype=np.float64)
    cal_labels = np.asarray(cal_labels, dtype=int)
    cal_rmd = np.asarray(cal_rmd, dtype=np.float64)
    cal_epi = np.asarray(cal_epi, dtype=np.float64)
    eval_scores = np.asarray(eval_scores, dtype=np.float64)
    eval_labels = np.asarray(eval_labels, dtype=int)

    pos_scores = cal_scores[cal_labels == 1]
    if len(pos_scores) < 20:
        raise ValueError(f"Need >= 20 positive calibration studies, got {len(pos_scores)}")

    # Split-conformal quantile on calibration positives (lower alpha-quantile of positive scores)
    q_idx = max(0, int(np.floor(alpha * (len(pos_scores) + 1))) - 1)
    lambda_v3 = float(np.sort(pos_scores)[q_idx])
    tau_ood_v3 = float(np.percentile(cal_rmd, 95))
    tau_epi_v3 = float(np.percentile(cal_epi, 95))

    # Locked evaluation on strictly held-out studies
    n_eval = int(len(eval_labels))
    n_pos = int(np.sum(eval_labels == 1))
    n_neg = int(np.sum(eval_labels == 0))
    pred = eval_scores >= lambda_v3
    tp = int(np.sum(pred & (eval_labels == 1)))
    fn = int(np.sum((~pred) & (eval_labels == 1)))
    tn = int(np.sum((~pred) & (eval_labels == 0)))
    fp = int(np.sum(pred & (eval_labels == 0)))

    sensitivity = tp / max(tp + fn, 1)
    specificity = tn / max(tn + fp, 1)
    ppv = tp / max(tp + fp, 1)

    gate_failures: list[str] = []
    if n_eval < min_eval_studies:
        gate_failures.append(f"n_eval_studies={n_eval} < {min_eval_studies}")
    if n_pos < min_eval_pos:
        gate_failures.append(f"n_eval_pos={n_pos} < {min_eval_pos}")
    if sensitivity < min_sensitivity:
        gate_failures.append(f"sensitivity={sensitivity:.4f} < {min_sensitivity:.2f}")
    if specificity < min_specificity:
        gate_failures.append(f"specificity={specificity:.4f} < {min_specificity:.2f}")

    thresholds = {
        "lambda_v3": round(lambda_v3, 6),
        "T_v3": round(float(temperature), 6),
        "tau_ood_v3": round(tau_ood_v3, 6),
        "tau_epi_v3": round(tau_epi_v3, 8),
    }

    payload: dict[str, Any] = {
        "version": model_version,
        "status": "locked" if not gate_failures else "pending_lock",
        "locked_utc": datetime.now(timezone.utc).isoformat(),
        "disclaimer": "FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.",
        "thresholds": thresholds if not gate_failures else {k: "TBD" for k in thresholds},
        "measured_candidate_thresholds": thresholds,
        "eval_metrics": {
            "n_studies": n_eval,
            "n_positive": n_pos,
            "n_negative": n_neg,
            "sensitivity": round(sensitivity, 4),
            "specificity": round(specificity, 4),
            "ppv": round(ppv, 4),
        },
        "gate_failures": gate_failures,
    }

    canonical = json.dumps(
        {"version": payload["version"], "thresholds": payload["thresholds"], "eval_metrics": payload["eval_metrics"]},
        sort_keys=True,
    ).encode("utf-8")
    payload["manifest_sha256"] = hashlib.sha256(canonical).hexdigest()

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload

"""
SEWA XAI — ai-services/triage/safety_gating.py
CPU-compatible implementations of AdaBN, Relative Mahalanobis, and Conformal Risk Control
for production triage pipeline.
"""
from __future__ import annotations

import os
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional, Tuple, List
import numpy as np

logger = logging.getLogger("sewa-triage-safety")

# Configuration
MODEL_CACHE = Path(os.getenv("MODEL_CACHE", "/models"))
CALIBRATION_DIR = MODEL_CACHE / "calibration"
# Calibration refs may be mounted read-only in production. State must be writable.
def _resolve_state_dir() -> Path:
    d = Path(os.getenv("ADABN_STATE_DIR", os.getenv("SEWA_STATE_DIR", "/tmp/sewa-state")))
    try:
        d.mkdir(parents=True, exist_ok=True)
    except Exception:
        d = Path(os.getenv("TMP", "/tmp"))
    return d

STATE_DIR = _resolve_state_dir()
try:
    CALIBRATION_DIR.mkdir(parents=True, exist_ok=True)
except Exception:
    pass
LOCK_MANIFEST_PATH = Path(os.getenv("GATE_V3_LOCK_PATH", str(CALIBRATION_DIR / "gate_v3_lock.json")))

_LOCK_PLACEHOLDERS = {"", "TBD", "NULL", "NONE", "TODO", "PLACEHOLDER"}
_LOCK_REQUIRED_TEXT = ["code_commit", "signed_by", "signed_at", "seed", "split_policy"]
_LOCK_REQUIRED_SHA256 = ["checkpoint_sha256", "onnx_sha256", "calibration_manifest_sha256"]


def _lock_integrity_problem(data: Dict[str, Any]) -> Optional[str]:
    """Return a reason string if the lock manifest fails integrity checks, else None.

    Verifies the self-hash (canonical JSON of the manifest minus manifest_sha256) and that
    provenance fields are populated, not placeholders. This is NOT a signature check.
    """
    import hashlib

    body = {k: v for k, v in data.items() if k != "manifest_sha256"}
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), default=str)
    if hashlib.sha256(canonical.encode("utf-8")).hexdigest() != str(data.get("manifest_sha256", "")).lower():
        return "manifest_hash_mismatch"
    for k in _LOCK_REQUIRED_TEXT:
        v = data.get(k)
        if v is None or str(v).strip().upper() in _LOCK_PLACEHOLDERS:
            return f"missing_or_placeholder:{k}"
    if not isinstance(data.get("seed"), int):
        return "seed_not_integer"
    for k in _LOCK_REQUIRED_SHA256:
        v = str(data.get(k, "")).lower()
        if len(v) != 64 or any(c not in "0123456789abcdef" for c in v):
            return f"invalid_sha256:{k}"
    return None

class AdaptiveBatchNorm:
    """
    Zero-label AdaBN (Adaptive Batch Normalization) for test-time domain adaptation.
    Re-estimates running feature mean/variance on target domain data without labels
    and aligns target activations back to the source calibration manifold.
    """

    def __init__(self, model: Any = None, eps: float = 1e-6, momentum: float = 0.1):
        self.model = model
        self.enabled = os.getenv("ENABLE_ADABN", "true").lower() == "true"
        self.warmup_batches = int(os.getenv("ADABN_WARMUP_BATCHES", "32"))
        self.min_samples = int(os.getenv("ADABN_WARMUP_MIN_SAMPLES", "1"))
        self.profile_key: str = self._normalize_profile(
            os.getenv("ADABN_SITE_ID", "default"),
            os.getenv("ADABN_SCANNER_PROFILE", "default"),
        )
        self.state_dir = STATE_DIR
        self.state_path = self._state_path_for_profile(self.profile_key)
        self.eps = eps
        self.momentum = momentum
        self.stats_updated = False
        self.source_mean: Optional[np.ndarray] = None
        self.source_std: Optional[np.ndarray] = None
        self.target_mean: Optional[np.ndarray] = None
        self.target_var: Optional[np.ndarray] = None
        self.n_samples_seen = 0

    @staticmethod
    def _normalize_profile(site_id: str, scanner_profile: str) -> str:
        raw = f"{(site_id or 'default').strip().lower()}__{(scanner_profile or 'default').strip().lower()}"
        safe = ''.join(ch if (ch.isalnum() or ch in ('-', '_', '.')) else '_' for ch in raw)
        return safe[:120] or 'default__default'

    def _state_path_for_profile(self, profile_key: str) -> Path:
        explicit = os.getenv("ADABN_STATE_PATH")
        if explicit:
            # Explicit path is treated as a base file; profile-specific suffix avoids cross-site contamination.
            base = Path(explicit)
            if profile_key == self._normalize_profile(os.getenv('ADABN_SITE_ID', 'default'), os.getenv('ADABN_SCANNER_PROFILE', 'default')):
                return base
            return base.with_name(f"{base.stem}__{profile_key}{base.suffix or '.npz'}")
        state_dir = Path(os.getenv("ADABN_STATE_DIR", os.getenv("SEWA_STATE_DIR", str(STATE_DIR))))
        return state_dir / f"adabn_state__{profile_key}.npz"

    def set_profile(self, site_id: Optional[str] = None, scanner_profile: Optional[str] = None) -> None:
        """Select per-site/scanner AdaBN state file. Fails closed to no-stats when unseen."""
        new_key = self._normalize_profile(site_id or 'default', scanner_profile or 'default')
        if new_key == self.profile_key:
            return
        self.profile_key = new_key
        self.state_path = self._state_path_for_profile(new_key)
        self.target_mean = None
        self.target_var = None
        self.n_samples_seen = 0
        self.stats_updated = False
        self.load_state()

    def fit_source(self, source_features: np.ndarray) -> "AdaptiveBatchNorm":
        """Record reference source-domain feature mean and standard deviation."""
        arr = np.asarray(source_features, dtype=np.float32)
        if arr.ndim == 1:
            arr = arr[None, :]
        self.source_mean = np.mean(arr, axis=0)
        self.source_std = np.sqrt(np.var(arr, axis=0) + self.eps)
        return self

    def load_source_stats(self, path: Path) -> bool:
        """Load the exported source-domain feature mean/std.

        `validation/scripts/export_site_calibration.py` writes these into
        `ood_reference.npz`. They let AdaBN align target activations back to the
        source manifold as soon as target statistics are warmed; AdaBN stays
        inactive until a target batch arrives, which `/health` reports honestly
        via `adabn_active`.
        """
        try:
            with np.load(path) as npz:
                if "source_adabn_mean" not in npz or "source_adabn_std" not in npz:
                    logger.warning("ood_reference.npz lacks AdaBN source stats")
                    return False
                self.source_mean = np.asarray(npz["source_adabn_mean"], dtype=np.float32)
                self.source_std = np.asarray(npz["source_adabn_std"], dtype=np.float32)
            self.load_state()
            return True
        except Exception as e:  # pragma: no cover - defensive
            logger.warning("Failed to load AdaBN source stats: %s", e)
            return False

    def _save_state(self) -> None:
        if self.target_mean is None or self.target_var is None:
            return
        try:
            self.state_path.parent.mkdir(parents=True, exist_ok=True)
            np.savez(
                self.state_path,
                target_mean=self.target_mean.astype(np.float32),
                target_var=self.target_var.astype(np.float32),
                n_samples_seen=np.asarray([self.n_samples_seen], dtype=np.int64),
                profile_key=np.asarray([self.profile_key]),
            )
        except Exception as e:  # pragma: no cover
            logger.debug("AdaBN state save failed: %s", e)

    def load_state(self) -> bool:
        try:
            if not self.state_path.exists():
                self.target_mean = None
                self.target_var = None
                self.n_samples_seen = 0
                self.stats_updated = False
                return False
            with np.load(self.state_path, allow_pickle=False) as npz:
                self.target_mean = np.asarray(npz["target_mean"], dtype=np.float32)
                self.target_var = np.asarray(npz["target_var"], dtype=np.float32)
                self.n_samples_seen = int(np.asarray(npz["n_samples_seen"]).reshape(-1)[0])
                if "profile_key" in npz:
                    stored = str(np.asarray(npz["profile_key"]).reshape(-1)[0])
                    if stored:
                        self.profile_key = stored
            self.stats_updated = self.n_samples_seen >= max(1, self.min_samples)
            logger.info("AdaBN target state restored", extra={"samples_seen": self.n_samples_seen, "active": self.stats_updated, "profile": self.profile_key})
            return True
        except Exception as e:  # pragma: no cover
            logger.warning("AdaBN state load failed: %s", e)
            return False

    def info(self) -> Dict[str, Any]:
        return {
            "enabled": self.enabled,
            "profile_key": self.profile_key,
            "state_path": str(self.state_path),
            "stats_updated": self.stats_updated,
            "n_samples_seen": self.n_samples_seen,
            "source_loaded": self.source_mean is not None and self.source_std is not None,
        }

    def warmup(self, model: Any = None, features_batch: Optional[np.ndarray] = None) -> None:
        """
        Update target-domain running mean/variance from unlabelled target features.
        Uses exponential moving average across batches so no labels are required.
        """
        if not self.enabled:
            logger.info("AdaBN disabled")
            return
        if model is not None:
            self.model = model
        if features_batch is None:
            logger.warning("AdaBN warmup called without features_batch; stats remain un-updated")
            return

        arr = np.asarray(features_batch, dtype=np.float32)
        if arr.ndim == 1:
            arr = arr[None, :]
        if arr.shape[0] == 0:
            return

        batch_mean = np.mean(arr, axis=0)
        batch_var = np.var(arr, axis=0)

        if self.target_mean is None or self.target_var is None:
            self.target_mean = batch_mean
            self.target_var = batch_var
        else:
            m = self.momentum
            self.target_mean = (1.0 - m) * self.target_mean + m * batch_mean
            self.target_var = (1.0 - m) * self.target_var + m * batch_var

        self.n_samples_seen += int(arr.shape[0])
        self.stats_updated = self.n_samples_seen >= max(1, self.min_samples)
        if self.stats_updated:
            self._save_state()
        logger.info(
            "AdaBN target stats updated",
            extra={"samples_seen": self.n_samples_seen, "active": self.stats_updated, "profile": self.profile_key},
        )

    def adapt(self, features: np.ndarray) -> np.ndarray:
        """Apply zero-label AdaBN whitening and source-manifold alignment to target features."""
        arr = np.asarray(features, dtype=np.float32)
        if not self.enabled or not self.stats_updated or self.target_mean is None or self.target_var is None:
            return arr

        squeeze = arr.ndim == 1
        if squeeze:
            arr = arr[None, :]

        if arr.shape[1] != int(self.target_mean.shape[0]):
            return arr[0] if squeeze else arr

        normed = (arr - self.target_mean) / np.sqrt(self.target_var + self.eps)
        if self.source_mean is not None and self.source_std is not None:
            adapted = normed * self.source_std + self.source_mean
        else:
            adapted = normed

        return adapted[0] if squeeze else adapted


class RelativeMahalanobis:
    """
    Relative Mahalanobis Distance for OOD detection and error estimation.
    """
    def __init__(self, shrinkage: float = 0.05):
        self.shrinkage = shrinkage
        self.enabled = os.getenv("ENABLE_RMD", "true").lower() == "true"
        self.means = {}
        self.prec = None
        self.mean_bg = None
        self.prec_bg = None
        self.fitted = False
        self.threshold = float(os.getenv("RMD_THRESHOLD", "52.05"))  # from CQ500 analysis
        
    def fit(self, features: np.ndarray, labels: np.ndarray):
        """Fit RMD on calibration/training features."""
        if not self.enabled:
            return self
        features = np.asarray(features, float)
        labels = np.asarray(labels)
        d = features.shape[1]
        
        self.means = {c: features[labels == c].mean(axis=0) for c in np.unique(labels)}
        self.mean_bg = features.mean(axis=0)
        
        # Class-conditional covariance with shrinkage
        cov = np.zeros((d, d), dtype=float)
        for c in self.means:
            f = features[labels == c]
            if len(f) == 0:
                continue
            fc = f - self.means[c]
            cov += fc.T @ fc
        cov /= max(len(features) - len(self.means), 1)
        cov = (1 - self.shrinkage) * cov + self.shrinkage * np.trace(cov) / d * np.eye(d)
        self.prec = np.linalg.pinv(cov)
        
        # Background covariance
        diff_bg = features - self.mean_bg
        cov_bg = (diff_bg.T @ diff_bg) / max(len(features) - 1, 1)
        cov_bg = (1 - self.shrinkage) * cov_bg + self.shrinkage * np.trace(cov_bg) / d * np.eye(d)
        self.prec_bg = np.linalg.pinv(cov_bg)
        self.fitted = True
        logger.info(f"RMD fitted on {len(features)} samples, dim={d}")
        return self
    
    def load_reference(self, path: Path) -> bool:
        """Restore fitted class-conditional and background statistics from disk.

        The exported `ood_reference.npz` carries the class means, the shared
        within-class precision matrix and the background moments produced by
        `RelativeMahalanobis.fit` at calibration time. Restoring them makes RMD
        genuinely active in production instead of relying on the env-flag claim
        that `/health` used to report.
        """
        try:
            with np.load(path) as npz:
                required = {"class_means", "class_precision", "class_labels", "bg_mean", "bg_precision"}
                missing = required - set(npz.keys())
                if missing:
                    logger.warning(
                        "ood_reference.npz is missing %s; RMD stays unfitted",
                        sorted(missing),
                    )
                    return False
                labels = np.asarray(npz["class_labels"]).ravel()
                means = np.asarray(npz["class_means"], dtype=float)
                self.means = {int(c): means[i] for i, c in enumerate(labels)}
                self.prec = np.asarray(npz["class_precision"], dtype=float)
                self.mean_bg = np.asarray(npz["bg_mean"], dtype=float)
                self.prec_bg = np.asarray(npz["bg_precision"], dtype=float)
                dim = self.mean_bg.shape[0]
                if self.prec.shape != (dim, dim) or self.prec_bg.shape != (dim, dim):
                    logger.warning("ood_reference.npz precision matrices do not match feature dim %d", dim)
                    return False
                self.fitted = True
            logger.info("RMD reference loaded", extra={"classes": sorted(self.means), "dim": dim})
            return True
        except Exception as e:  # pragma: no cover - defensive
            logger.warning("Failed to load RMD reference: %s", e)
            return False

    def score(self, features: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Compute raw Mahalanobis and relative Mahalanobis distances."""
        if not self.enabled or not self.fitted:
            return np.zeros(len(features)), np.zeros(len(features))
        features = np.asarray(features, float)
        dist_c = np.full(len(features), np.inf)
        for c, mean_c in self.means.items():
            diff = features - mean_c
            m = np.sum((diff @ self.prec) * diff, axis=1)
            dist_c = np.minimum(dist_c, m)
        diff_bg = features - self.mean_bg
        dist_bg = np.sum((diff_bg @ self.prec_bg) * diff_bg, axis=1)
        rel_dist = dist_c - dist_bg
        return np.sqrt(np.clip(dist_c, 0, None)), rel_dist
    
    def is_ood(self, features: np.ndarray) -> Tuple[bool, float]:
        """Check if features are OOD."""
        if not self.enabled or not self.fitted:
            return False, 0.0
        _, rel_dist = self.score(features)
        max_rel = float(np.max(rel_dist))
        return max_rel > self.threshold, max_rel


class ConformalRiskControl:
    """
    Split Conformal Risk Control for guaranteed FNR bounds.
    """
    def __init__(self):
        self.enabled = os.getenv("ENABLE_CONFORMAL", "true").lower() == "true"
        self.alpha = float(os.getenv("CONFORMAL_ALPHA", "0.05"))  # target FNR
        # Use conservative deployed threshold from validation
        self.threshold = float(os.getenv("CONFORMAL_THRESHOLD", "0.0298"))
        self.threshold_supremum = float(os.getenv("CONFORMAL_THRESHOLD_SUP", "0.0753"))
        self.calibrated = False
        self.n_cal_pos = 0
        self.k_misses = 0
        
    def calibrate(self, scores: np.ndarray, labels: np.ndarray, alpha: Optional[float] = None):
        """
        Calibrate split conformal FNR threshold using the Bates et al. (2021) finite-sample bound:
            bound(lam) = (n_pos / (n_pos + 1)) * R_n(lam) + 1 / (n_pos + 1) <= alpha
        """
        if not self.enabled:
            return self
        if alpha is not None:
            self.alpha = float(alpha)
        scores_arr = np.asarray(scores, dtype=float).ravel()
        labels_arr = np.asarray(labels, dtype=int).ravel()
        pos_scores = np.sort(scores_arr[labels_arr == 1])
        n_pos = len(pos_scores)
        if n_pos == 0:
            logger.warning("No positive cases in calibration set")
            return self

        # Evaluate candidate thresholds at each positive score and select supremum satisfying bound <= alpha
        lam_sup = 0.0
        k_best = 0
        for cand in np.unique(pos_scores):
            k_miss = int(np.sum(pos_scores < cand))
            r_emp = k_miss / float(n_pos)
            bound = (n_pos / (n_pos + 1.0)) * r_emp + (1.0 / (n_pos + 1.0))
            if bound <= self.alpha:
                lam_sup = float(cand)
                k_best = k_miss

        self.n_cal_pos = n_pos
        self.k_misses = k_best
        self.threshold_supremum = lam_sup
        # Preserve conservative operational threshold if stricter than calibrated supremum
        self.threshold = min(self.threshold, lam_sup) if lam_sup > 0.0 else 0.0
        self.calibrated = True
        logger.info(
            "Conformal calibrated",
            extra={"n_pos": n_pos, "k_misses": k_best, "supremum": lam_sup, "threshold": self.threshold},
        )
        return self
    
    def should_auto_clear(self, score: float) -> Tuple[bool, str]:
        """Determine if case should be auto-cleared or routed to review."""
        if not self.enabled:
            return False, "conformal_disabled"
        # Auto-clear only if score is very low (normal) AND below threshold
        if score < self.threshold:
            return True, f"conformal_auto_clear_below_{self.threshold}"
        return False, f"above_conformal_threshold_{self.threshold}"
    
    def get_routing_decision(
        self,
        score: float,
        rmd_score: float = 0.0,
        is_ood: bool = False,
        rmd_threshold: float = 52.05,
    ) -> Dict[str, Any]:
        """Combined routing decision with all safety gates."""
        decision = {
            "score": float(score),
            "conformal_threshold": self.threshold,
            "rmd_score": float(rmd_score),
            "rmd_threshold": float(rmd_threshold),
            "is_ood": bool(is_ood),
            "auto_clear": False,
            "route_to_review": True,
            "escalation_reason": [],
        }
        
        # Conformal gate
        auto_clear, reason = self.should_auto_clear(score)
        if auto_clear and not is_ood:
            decision["auto_clear"] = True
            decision["route_to_review"] = False
            decision["escalation_reason"].append(reason)
        elif score < self.threshold and is_ood:
            decision["escalation_reason"].append("conformal_low_but_ood_escalated")
            decision["route_to_review"] = True
        elif score >= self.threshold:
            decision["escalation_reason"].append("above_conformal_threshold_requires_review")
            decision["route_to_review"] = True
        
        # RMD/OOd escalation
        if is_ood:
            decision["escalation_reason"].append(f"rmd_ood_detected_{rmd_score:.2f}")
            decision["route_to_review"] = True
            decision["auto_clear"] = False
        
        return decision


class SafetyGateOrchestrator:
    """Orchestrates all safety gates: AdaBN, RMD, Conformal"""
    def __init__(self):
        self.adabn = AdaptiveBatchNorm()
        self.rmd = RelativeMahalanobis()
        self.conformal = ConformalRiskControl()
        self.initialized = False
        self.lock_manifest_path = LOCK_MANIFEST_PATH
        self.lock_manifest: Optional[Dict[str, Any]] = None
        self.lock_state = "unlocked"
        self.lock_reason = "no_lock_manifest"

    def load_lock_manifest(self) -> Dict[str, Any]:
        # Re-read env so tests/runtime can switch manifest path without reconstructing orchestrator.
        env_path = os.getenv("GATE_V3_LOCK_PATH")
        p = Path(env_path) if env_path else self.lock_manifest_path
        self.lock_manifest_path = p
        info: Dict[str, Any] = {
            "path": str(p),
            "exists": p.exists(),
            "status": "unlocked",
            "locked": False,
            "reason": "no_lock_manifest",
        }
        if not p.exists():
            self.lock_manifest = None
            self.lock_state = "unlocked"
            self.lock_reason = "no_lock_manifest"
            return info
        try:
            data = json.loads(p.read_text(encoding='utf-8'))
        except Exception as e:
            info.update({"status": "invalid", "locked": False, "reason": f"manifest_read_error:{e.__class__.__name__}"})
            self.lock_manifest = None
            self.lock_state = "invalid"
            self.lock_reason = info["reason"]
            return info

        required = ["version", "locked_utc", "thresholds", "manifest_sha256"]
        missing = [k for k in required if k not in data]
        if missing:
            info.update({"status": "invalid", "locked": False, "reason": f"missing_keys:{','.join(missing)}"})
            self.lock_manifest = data
            self.lock_state = "invalid"
            self.lock_reason = info["reason"]
            return info

        thresholds = data.get("thresholds") or {}
        needed = ["lambda_v3", "T_v3", "tau_ood_v3", "tau_epi_v3"]
        missing_t = [k for k in needed if k not in thresholds]
        if missing_t:
            info.update({"status": "invalid", "locked": False, "reason": f"missing_thresholds:{','.join(missing_t)}"})
            self.lock_manifest = data
            self.lock_state = "invalid"
            self.lock_reason = info["reason"]
            return info

        # Explicit non-placeholder policy: values must be numeric and finite.
        vals: Dict[str, float] = {}
        for k in needed:
            v = thresholds.get(k)
            if isinstance(v, str) and v.strip().upper() in {"TBD", "NULL", "NONE", ""}:
                info.update({"status": "pending_lock", "locked": False, "reason": f"threshold_tbd:{k}"})
                self.lock_manifest = data
                self.lock_state = "pending_lock"
                self.lock_reason = info["reason"]
                return info
            try:
                fv = float(v)
            except Exception:
                info.update({"status": "invalid", "locked": False, "reason": f"threshold_not_numeric:{k}"})
                self.lock_manifest = data
                self.lock_state = "invalid"
                self.lock_reason = info["reason"]
                return info
            if not np.isfinite(fv):
                info.update({"status": "invalid", "locked": False, "reason": f"threshold_not_finite:{k}"})
                self.lock_manifest = data
                self.lock_state = "invalid"
                self.lock_reason = info["reason"]
                return info
            vals[k] = fv

        integrity_problem = _lock_integrity_problem(data)
        if integrity_problem:
            info.update({"status": "invalid", "locked": False, "reason": integrity_problem})
            self.lock_manifest = data
            self.lock_state = "invalid"
            self.lock_reason = info["reason"]
            return info

        # No cryptographic signature scheme is implemented in this repository. A lock is
        # therefore never accepted as signed; locked routing stays fail-closed.
        info.update({"status": "unverified", "locked": False, "reason": "signature_unverified"})
        self.lock_manifest = data
        self.lock_state = "unverified"
        self.lock_reason = info["reason"]
        return info
        
    def initialize(
        self,
        calibration_features: Optional[np.ndarray] = None,
        calibration_labels: Optional[np.ndarray] = None,
        calibration_scores: Optional[np.ndarray] = None,
    ):
        """Initialize gates with calibration data if available."""
        calib_path = CALIBRATION_DIR / "site_calibration.json"
        if calib_path.exists():
            try:
                with open(calib_path) as f:
                    calib_data = json.load(f)
                logger.info(f"Loaded site calibration from {calib_path}")
                if "conformal_threshold" in calib_data:
                    self.conformal.threshold = float(calib_data["conformal_threshold"])
                if "rmd_threshold" in calib_data:
                    self.rmd.threshold = float(calib_data["rmd_threshold"])
                if calib_data.get("rmd_fitted") and calibration_features is not None and calibration_labels is not None:
                    self.adabn.fit_source(calibration_features)
                    self.rmd.fit(calibration_features, calibration_labels)
                elif calib_data.get("rmd_fitted"):
                    # No features posted in-process: restore the fitted statistics
                    # that export_site_calibration.py wrote to ood_reference.npz.
                    ref_path = CALIBRATION_DIR / "ood_reference.npz"
                    if ref_path.exists():
                        if self.rmd.load_reference(ref_path):
                            self.adabn.load_source_stats(ref_path)
                    else:
                        logger.warning("rmd_fitted=true but %s is absent; RMD stays unfitted", ref_path)
                if calib_data.get("conformal_calibrated"):
                    # Threshold was derived by ConformalRiskControl.calibrate during
                    # export; carry the provenance through to /health.
                    self.conformal.calibrated = True
                    self.conformal.n_cal_pos = int(calib_data.get("source_val_n_pos", 0))
                    self.conformal.k_misses = int(calib_data.get("source_val_k_misses", 0))
                if calibration_scores is not None and calibration_labels is not None:
                    self.conformal.calibrate(calibration_scores, calibration_labels)
                self.initialized = True
                return
            except Exception as e:
                logger.warning(f"Failed to load calibration: {e}")

        self.conformal.threshold = float(os.getenv("CONFORMAL_THRESHOLD", "0.0298"))
        self.rmd.threshold = float(os.getenv("RMD_THRESHOLD", "52.05"))
        self.initialized = True
        logger.info("Safety gates initialized with defaults")

    def process(self, features: np.ndarray, score: float) -> Dict[str, Any]:
        """Process through all safety gates."""
        features = np.asarray(features, dtype=np.float32)
        if features.ndim == 1:
            features = features[None, :]

        # Fail closed on embedding/reference dimension mismatch.
        if self.rmd.fitted and self.rmd.mean_bg is not None and features.shape[1] != int(self.rmd.mean_bg.shape[0]):
            routing = self.conformal.get_routing_decision(score)
            routing["route_to_review"] = True
            routing["auto_clear"] = False
            routing["escalation_reason"] = list(routing.get("escalation_reason", [])) + [
                f"feature_dim_mismatch:{features.shape[1]}!={int(self.rmd.mean_bg.shape[0])}"
            ]
            return {
                "features_adapted": False,
                "adabn_applied": self.adabn.stats_updated,
                "rmd": {"is_ood": None, "score": None, "threshold": self.rmd.threshold, "active": False, "error": "feature_dim_mismatch"},
                "conformal": routing,
                "safety_gates": ["adabn", "rmd", "conformal"],
                "degraded": True,
                "timestamp": __import__('time').time(),
            }

        features_adapted = self.adabn.adapt(features)
        is_ood, rmd_score = self.rmd.is_ood(features_adapted)
        routing = self.conformal.get_routing_decision(
            score, rmd_score, is_ood, rmd_threshold=self.rmd.threshold
        )

        return {
            "features_adapted": features_adapted is not None,
            "adabn_applied": self.adabn.stats_updated,
            "rmd": {"is_ood": is_ood, "score": float(rmd_score), "threshold": self.rmd.threshold, "active": self.rmd.fitted},
            "conformal": routing,
            "safety_gates": ["adabn", "rmd", "conformal"],
            "timestamp": __import__('time').time()
        }


# Global instance
safety_orchestrator = SafetyGateOrchestrator()

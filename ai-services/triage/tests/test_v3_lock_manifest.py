from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

TRIAGE_DIR = Path(__file__).resolve().parents[1]
if str(TRIAGE_DIR) not in sys.path:
    sys.path.insert(0, str(TRIAGE_DIR))

from safety_gating import SafetyGateOrchestrator  # noqa: E402


def test_lock_manifest_missing_blocks(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv('GATE_V3_LOCK_PATH', str(tmp_path / 'missing.json'))
    o = SafetyGateOrchestrator()
    info = o.load_lock_manifest()
    assert info['locked'] is False
    assert info['status'] == 'unlocked'


def test_lock_manifest_tbd_blocks(tmp_path: Path, monkeypatch) -> None:
    p = tmp_path / 'gate_v3_lock.json'
    p.write_text(json.dumps({
        'version': 'v3-lock-draft',
        'locked_utc': None,
        'manifest_sha256': 'TBD',
        'thresholds': {'lambda_v3': 'TBD', 'T_v3': 'TBD', 'tau_ood_v3': 'TBD', 'tau_epi_v3': 'TBD'}
    }), encoding='utf-8')
    monkeypatch.setenv('GATE_V3_LOCK_PATH', str(p))
    o = SafetyGateOrchestrator()
    info = o.load_lock_manifest()
    assert info['locked'] is False
    assert info['status'] == 'pending_lock'


def _full_manifest(**overrides) -> dict:
    body = {
        'version': 'v3-locked-test',
        'locked_utc': '2026-12-17T00:00:00Z',
        'thresholds': {'lambda_v3': 0.03, 'T_v3': 1.0, 'tau_ood_v3': 50.0, 'tau_epi_v3': 0.01},
        'code_commit': 'a1b2c3d4e5f6071829304152637485960a1b2c3d',
        'signed_by': 'TEST-SIGNATORY',
        'signed_at': '2026-12-17T00:00:00Z',
        'seed': 42,
        'split_policy': 'patient-disjoint',
        'checkpoint_sha256': 'a' * 64,
        'onnx_sha256': 'b' * 64,
        'calibration_manifest_sha256': 'c' * 64,
    }
    body.update(overrides)
    digest = hashlib.sha256(json.dumps(
        {k: v for k, v in body.items()}, sort_keys=True, separators=(',', ':'), default=str
    ).encode('utf-8')).hexdigest()
    return {**body, 'manifest_sha256': digest}


def _load(tmp_path: Path, monkeypatch, manifest: dict) -> dict:
    p = tmp_path / 'gate_v3_lock.json'
    p.write_text(json.dumps(manifest), encoding='utf-8')
    monkeypatch.setenv('GATE_V3_LOCK_PATH', str(p))
    return SafetyGateOrchestrator().load_lock_manifest()


def test_lock_manifest_hash_mismatch_rejected(tmp_path: Path, monkeypatch) -> None:
    m = _full_manifest()
    m['thresholds']['lambda_v3'] = 0.04
    info = _load(tmp_path, monkeypatch, m)
    assert info['locked'] is False
    assert info['reason'] == 'manifest_hash_mismatch'


def test_lock_manifest_fully_populated_still_unverified_without_signature(tmp_path: Path, monkeypatch) -> None:
    info = _load(tmp_path, monkeypatch, _full_manifest())
    assert info['locked'] is False
    assert info['reason'] == 'signature_unverified'


def test_lock_manifest_placeholder_provenance_rejected(tmp_path: Path, monkeypatch) -> None:
    info = _load(tmp_path, monkeypatch, _full_manifest(code_commit='TBD'))
    assert info['locked'] is False
    assert info['reason'] == 'missing_or_placeholder:code_commit'

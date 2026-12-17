from __future__ import annotations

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


def test_lock_manifest_numeric_passes_structural_check(tmp_path: Path, monkeypatch) -> None:
    p = tmp_path / 'gate_v3_lock.json'
    p.write_text(json.dumps({
        'version': 'v3-locked-test',
        'locked_utc': '2026-12-17T00:00:00Z',
        'manifest_sha256': 'abc123',
        'thresholds': {'lambda_v3': 0.03, 'T_v3': 1.0, 'tau_ood_v3': 50.0, 'tau_epi_v3': 0.01}
    }), encoding='utf-8')
    monkeypatch.setenv('GATE_V3_LOCK_PATH', str(p))
    o = SafetyGateOrchestrator()
    info = o.load_lock_manifest()
    assert info['locked'] is True
    assert info['status'] == 'locked'
    assert info['thresholds']['lambda_v3'] == 0.03

"""Readiness probe and REQUIRE_SITE_CALIBRATION startup guard (fail-closed, default off)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

TRIAGE_DIR = Path(__file__).resolve().parents[1]
if str(TRIAGE_DIR) not in sys.path:
    sys.path.insert(0, str(TRIAGE_DIR))


def test_readyz_reports_ready_by_default_when_model_loaded(client) -> None:
    resp = client.get("/readyz")
    body = resp.json()
    assert body["readiness_requires_safety"] is False
    assert body["not_for_clinical_use"] is True
    assert resp.status_code == (200 if body["model_loaded"] else 503)


def test_readyz_fails_when_safety_required_and_degraded(client, monkeypatch) -> None:
    main = sys.modules["sewa_triage_main"] if "sewa_triage_main" in sys.modules else None
    if main is None:
        from main import app  # noqa: F401  (ensures module import path is set)
        main = sys.modules["main"]
    monkeypatch.setattr(main, "READINESS_REQUIRE_SAFETY", True)
    resp = client.get("/readyz")
    body = resp.json()
    assert body["safety_degraded"] is True
    assert resp.status_code == 503
    assert body["ready"] is False


def test_require_site_calibration_refuses_unfitted_startup(monkeypatch) -> None:
    import asyncio

    main = sys.modules.get("sewa_triage_main") or sys.modules.get("main")
    if main is None:
        pytest.skip("triage main module not importable in this context")
    monkeypatch.setattr(main, "REQUIRE_SITE_CALIBRATION", True)
    monkeypatch.setattr(main.safety_orchestrator.rmd, "fitted", False)
    monkeypatch.setattr(main.safety_orchestrator.conformal, "calibrated", False)
    monkeypatch.setattr(main, "safety_orchestrator", main.safety_orchestrator)

    async def run() -> None:
        async with main.lifespan(main.app):
            pass

    with pytest.raises(RuntimeError, match="REQUIRE_SITE_CALIBRATION"):
        asyncio.run(run())

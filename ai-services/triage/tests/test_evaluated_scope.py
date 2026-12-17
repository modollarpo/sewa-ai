"""Evaluated-scope guard tests for triage /triage/predict.

Ensures non-CT-Head modalities (e.g. CT Chest PE) are explicitly flagged as
outside v2.4.1 evaluated scope and forced to human review with auto_clear=False.
"""
from __future__ import annotations

import base64
import io

from PIL import Image


def _img_b64() -> str:
    img = Image.new("L", (64, 64), color=120)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")


def test_ct_head_is_in_evaluated_scope(client) -> None:
    resp = client.post(
        "/triage/predict",
        json={
            "scan_id": "SCOPE-CT-HEAD-01",
            "modality": "CT",
            "body_part": "Head",
            "image_data": _img_b64(),
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["in_evaluated_scope"] is True
    assert body["scope_status"] == "retrospective_public_ich_only"


def test_ct_chest_is_flagged_unevaluated_and_forced_to_review(client) -> None:
    resp = client.post(
        "/triage/predict",
        json={
            "scan_id": "SCOPE-CT-CHEST-01",
            "modality": "CT",
            "body_part": "Chest",
            "image_data": _img_b64(),
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["in_evaluated_scope"] is False
    assert body["scope_status"] == "unevaluated_modality_scope"
    assert body["urgency"] in {"URGENT", "CRITICAL"}
    assert body["routing_decision"]["route_to_review"] is True
    assert body["routing_decision"]["auto_clear"] is False
    assert "unevaluated_modality_scope" in body["routing_decision"]["escalation_reason"]

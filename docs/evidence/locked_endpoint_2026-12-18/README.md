# Locked-endpoint fail-closed evidence — 2026-12-18

FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE. NOT FOR ROUTING.

A synthetic CT/Head request was sent to `/triage/study-v3-locked` through FastAPI `TestClient`, with `GATE_V3_LOCK_PATH` pointing at a missing manifest in an isolated temporary model cache.

Captured result:

- HTTP `200`
- `thresholds_locked: false`
- `lock_manifest.reason: no_lock_manifest`
- `routing_decision.status: blocked`
- `routing_decision.route_to_review: true`
- `routing_decision.auto_clear: false`
- `not_for_clinical_use: true`
- disclaimer contains `NOT CLINICAL EVIDENCE`

The isolated test process used demo weights (`backend: demo`, `demo_mode: true`); that is intentional isolation and does not describe the production deployment. This capture proves the fail-closed branch of the endpoint. It does not create a v3 lock, activate v3 thresholds, or authorize routing.

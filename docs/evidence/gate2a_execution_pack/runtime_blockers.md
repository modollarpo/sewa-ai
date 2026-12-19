# Gate 2A / Runtime Blockers (Exact, Repo-Verified)

**Document status:** Working technical blocker record. Not clinical evidence.
**Prepared:** 2026-12-19
**Marking:** **FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.**

## 1. Live production/runtime blockers (verified 2026-12-18/19)

Source: live triage pod `/health` captured in `docs/evidence/production_baseline_2026-12-18.json` and live-prod locked-endpoint capture `docs/evidence/locked_endpoint_2026-12-18/live_prod_study_v3_locked_blocked_response.json`.

| Blocker | Observed state | Why it blocks | Can we fix ourselves now? |
|---|---|---|---|
| Signed v3 lock manifest missing | `v3_lock.exists=false`, `status=unlocked`, `reason=no_lock_manifest`; `/triage/study-v3-locked` returns blocked | `v3_locked_routing_ready` requires a valid locked manifest; locked endpoint fails closed by design | **No (honestly).** Only after qualifying cohort + signed SAP + independent calibration/lock. Template exists; do not create fake lock. |
| v3 thresholds not locked | `lambda_v3/T_v3/tau_ood_v3/tau_epi_v3 = TBD` | No authorised v3 routing thresholds | **No.** Must come from Gate 2A calibration partition only. No v2a1/CQ500 import. |
| Head-only MC checkpoint missing | `head_only_mc.status=checkpoint_missing`, `checkpoint=/models/triage_v2.4.1.pt`, `not_for_routing=true` | v3 locked/prototype study paths mark head-only MC as required measured signal; missing checkpoint => blocked/degraded | **Only if real checkpoint is provided.** Cannot create/train/fake it. If provided: hash-verify, upload to `/models`, re-check `/health`. |
| AdaBN not warmed/active | `adabn_active=false`, `adabn_profile.n_samples_seen=0`, `stats_updated=false` | `/health` sets `safety_degraded=true` when AdaBN not warmed; `shadow_mode_runtime_ready` and `v3_locked_routing_ready` require `adabn_active=true` | **Not honestly now.** Needs real target-site/scanner embeddings from approved data flow. Synthetic warmup would be misleading. State is also ephemeral (`/tmp/sewa-state`), reset on restart. |
| Safety/runtime readiness degraded | `safety_degraded=true`, `shadow_mode_runtime_ready=false`, `v3_locked_routing_ready=false` | Runtime is intentionally not ready for shadow/locked routing | **Partially downstream.** Clears only when real prerequisites are satisfied. Do not force green. |
| Production has no test users | prod DB: `specialists` tenant only, 0 users | Cannot capture prod UI evidence | **By design.** Do not create prod test users without explicit approval. Use local/isolated env if UI capture is required. |
| No live Trust EHR/PACS evidence | Shadow MLLP/STOW-RS only | Shadow != Trust integration | **No.** Needs Trust endpoints/access/governance. |

## 2. Code-level conditions (why flags are false)

From `ai-services/triage/main.py` and `ai-services/triage/safety_gating.py`:

- `adabn_active` / `stats_updated` becomes true only after AdaBN sees enough real embedding samples (`ADABN_WARMUP_MIN_SAMPLES`, default 1) via `warmup(features_batch=...)`.
- `safety_degraded` is true when `not adabn.stats_updated` (or RMD not fitted, feature extractor not ready, safety disabled/missing).
- `shadow_mode_runtime_ready` requires: model loaded, safety enabled, orchestrator present, RMD fitted, conformal calibrated, AdaBN active, feature extractor ready.
- `v3_locked_routing_ready` requires all of the above **plus** a valid locked manifest (`load_lock_manifest().locked == true`).
- Head-only MC loads only when `TRIAGE_PT_MODEL` / `/models/triage_{version}.pt` exists and is loadable; missing checkpoint => `checkpoint_missing`, not measured.
- `/triage/study-v3-locked` blocks on: missing/invalid lock, missing embedding, RMD not active, conformal not calibrated, AdaBN not warmed, head-only MC not measured, feature-dim mismatch.

## 3. What we can do now (without fabrication)

- Keep fail-closed behavior and `not_for_clinical_use=true`.
- Prepare Gate 2A execution pack/templates (this folder).
- Verify/record hashes of existing deployed artifacts (done).
- Run local unit tests for lock generator/safety code (done previously).
- Prepare cohort-manifest schema and data-quality checks for a *future* qualifying cohort.
- If a real PT checkpoint is supplied, verify hash/shape/loadability and (with explicit approval) upload to `/models`.
- If approved target-site data is later available, capture AdaBN warmup evidence as real runtime evidence (not synthetic).

## 4. What we must not do

- Do not create a fake/synthetic `gate_v3_lock.json` and call it locked.
- Do not import v2a1/CQ500 thresholds as v3 thresholds.
- Do not warm AdaBN with synthetic/random data and present as production readiness.
- Do not claim shadow-mode readiness, v3 locked routing readiness, or clinical validity.
- Do not create production test users or mutate prod auth without explicit approval.
- Do not describe head-only MC as measured/active until checkpoint is present and measured.
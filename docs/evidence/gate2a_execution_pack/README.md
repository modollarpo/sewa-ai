# Gate 2A Execution Pack (Working Templates)

**Document status:** Working templates/checklists only. Not a signed SAP, not a locked manifest, not cohort evidence, and not clinical validation.
**Prepared:** 2026-12-19
**Marking:** **FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.**

## Purpose

This pack provides execution templates for Gate 2A so the team can prepare the process without fabricating evidence.

It does **not** close Gate 2A. Gate 2A remains blocked until an independent qualifying cohort is acquired, blinded reads are completed under a signed SAP, and `gate_v3_lock.json` is generated and signed from real qualifying data.

## Hard rules (non-negotiable)

- Cohort must be **independent, patient-disjoint, non-CQ500/non-RSNA** adult non-contrast head CT.
- Minimums: `N >= 500` studies, `>= 100` ICH-positive, `>= 400` ICH-negative (per Gate 2A protocol/SAP target).
- Split must be **patient/study disjoint** between calibration and evaluation. No leakage.
- `lambda_v3`, `T_v3`, `tau_ood_v3`, `tau_epi_v3` remain **TBD** until lock. Do not import v2a1/CQ500 values (`lambda=0.0298`, `0.0753`, `T=2.426`, `tau_ood=52.05`, `FNR 3.70%` etc.) as v3-locked values.
- Lock manifest is produced only by `validation/prototype_25d/gate_v3_calibration_lock.py` (or an independently reviewed equivalent) on real qualifying data, after pre-registered freeze.
- No autonomous clearance. `auto_clear=false`. Consultant radiologist sign-off remains mandatory.
- Every output marked: **FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.**

## Contents

| File | Use |
|---|---|
| `cohort_acquisition_plan.md` | Realistic routes to acquire a qualifying external cohort; governance and data requirements. |
| `feasibility_data_request_pack.md` | Feasibility-only outreach/request template (aggregate counts/capability only; no patient data). |
| `feasibility_data_request_targets_2026-12-19.md` | Target custodian/contact list, drafts, and outreach log (user-reported sent 2026-12-19; awaiting replies). |
| `runtime_blockers.md` | Exact current runtime blockers and what can/cannot be fixed without real artifacts/data. |
| `lock_runbook.md` | Step-by-step runbook for calibration/test freeze and `gate_v3_lock.json` generation. |
| `hash_signature_checklist.md` | Evidence/hash/signature checklist before and after lock. |
| `templates/cohort_manifest_template.csv` | Per-study cohort manifest template (hashed IDs only). |
| `templates/cohort_manifest.schema.json` | Manifest field schema/checks. |
| `templates/split_manifest_template.json` | Calibration/evaluation split manifest template. |
| `templates/blinded_read_template.csv` | Reader capture template (blinded). |
| `templates/adjudication_log_template.csv` | Third-reader/adjudication template. |
| `templates/sap_signoff_template.md` | SAP/sign-off capture template (no signatures). |

## Current status (2026-12-19)

- Gate 2A is **not closed**.
- No qualifying independent cohort manifest exists.
- No blinded reads/adjudication evidence exists.
- No signed `gate_v3_lock.json` exists; live prod `/health` reports `v3_lock=no_lock_manifest`, `v3_locked_routing_ready=false`.
- Head-only MC checkpoint `/models/triage_v2.4.1.pt` is missing; `head_only_mc=checkpoint_missing`.
- Triage safety runtime is fail-closed for routing readiness: `safety_degraded=true`, `shadow_mode_runtime_ready=false`, `adabn_active=false` (`n_samples_seen=0`).

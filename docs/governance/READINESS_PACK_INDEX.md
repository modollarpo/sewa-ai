# SEWA XAI — Readiness Pack Index

**Document status:** Working readiness pack. Not a protocol amendment, not a Statistical Analysis Plan, not regulatory approval, and not evidence of clinical validation.  
**Prepared:** 2026-12-18  
**Repository baseline:** branch `main`, commit `6b5d472c9d8491d8f3f2af2f75db7467bc8a78d9`  
**Marking:** **FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.**

---

## 1. Purpose

This pack converts the delivered engineering work into an auditable readiness trail for SEWA-SHADOW-1 and Gate 2A. It separates:

1. what is **verified now** from the repository or live service,
2. what is **reported from earlier verification** but not re-fetched in this pack,
3. what remains **open, unsigned, or not evidenced**.

It does **not** promote RC2 to a canonical/submitted protocol. RC1 remains the protocol base; RC2 remains a working draft only.

---

## 2. Pack contents

| Document | Path | Purpose |
|---|---|---|
| Activation readiness matrix | [`SEWA_SHADOW_1_Activation_Readiness_Matrix.md`](SEWA_SHADOW_1_Activation_Readiness_Matrix.md) | Master tracker for whether SEWA-SHADOW-1 may be activated. |
| Gate 2A evidence index | [`../evidence/Gate_2A_Evidence_Index.md`](../evidence/Gate_2A_Evidence_Index.md) | Inventory of available Gate 2A technical evidence and missing evidence. |
| Production baseline release record | [`Production_Baseline_Release_Record.md`](Production_Baseline_Release_Record.md) | Reproducible snapshot of the current production/release candidate state. |

---

## 3. Source boundary used for this pack

### Verified during preparation

- Git HEAD: `6b5d472c9d8491d8f3f2af2f75db7467bc8a78d9`.
- Public backend `/health` and `/api/v1/status/services` snapshots captured on 2026-12-18.
- Public AI health proxy snapshots for triage, mammography and retinal captured on 2026-12-18.
- Local SHA-256 hashes for model/calibration artefacts present in the working tree.
- Local test execution: `python -m pytest ai-services/triage/tests -q` → **50 passed, 3 warnings**.
- Local Gate 2A lock test execution: `python -m pytest ai-services/triage/tests/test_gate_v3_calibration_lock.py -q` → **3 passed, 1 warning**.
- Live Azure verification through the triage pod's mounted `models` share: production model hashes, ONNX graph outputs, calibration artefact hashes, registry content and absence of `gate_v3_lock.json`.
- Full triage pod `/health` JSON, including `safety_degraded=true`, `shadow_mode_runtime_ready=false`, `head_only_mc=checkpoint_missing`, `rmd_active=true`, `conformal_calibrated=true`, `adabn_active=false` and `not_for_clinical_use=true`.
- AKS deployment image references: all application services were on `main-6b5d472c`; six were subsequently digest-pinned with approval and all six rollouts completed successfully.
- ACR index digests captured for all 11 application tags; Kubernetes imageIDs captured per pod. All 24 pods resolve to the same amd64 application manifest as their ACR tag digest; the differing index digests are attestation artifacts, not code drift.
- Post-remediation health re-verified: backend healthy (`2.4.1`), 14 operational services, triage/mammography/retinal proxies healthy.
- Raw evidence snapshot: [`../evidence/production_baseline_2026-12-18.json`](../evidence/production_baseline_2026-12-18.json).
- CI/CD green-run metadata, job conclusions and full logs archived for runs `50091533643` and `50091533562` at HEAD `6b5d472c`: [`../evidence/ci_green_2026-12-18/README.md`](../evidence/ci_green_2026-12-18/README.md).
- Backend integration tests re-run and archived: MLLP ACK, DICOM STOW-RS and FHIR retry; exit `0`, 3 suites / 6 tests passed: [`../evidence/integration_tests_2026-12-18/README.md`](../evidence/integration_tests_2026-12-18/README.md).
- Live shadow integration captures archived before namespace cleanup: real backend MLLP ORU^R01 → shadow listener `MSA|AA`, and real backend DICOM Basic Text SR STOW-RS → live Orthanc HTTP 200: [`../evidence/shadow_integration_2026-12-18/README.md`](../evidence/shadow_integration_2026-12-18/README.md).
- Synthetic locked-endpoint fail-closed response archived with `auto_clear: false` and `no_lock_manifest`: [`../evidence/locked_endpoint_2026-12-18/README.md`](../evidence/locked_endpoint_2026-12-18/README.md).
- Evidence-batch file inventory and hashes: [`../evidence/evidence_batch_2026-12-18_manifest.json`](../evidence/evidence_batch_2026-12-18_manifest.json); shadow capture manifest: [`../evidence/shadow_integration_2026-12-18_manifest.json`](../evidence/shadow_integration_2026-12-18_manifest.json).

### Reported in the repository work state but not fully re-fetched here

- None for the shadow MLLP/STOW integration captures named above. The archived shadow captures are **not** Trust EHR/PACS integrations.

Live Trust EHR/PACS integration evidence remains open and must be archived before submission or sign-off.

---

## 4. Activation decision rule

SEWA-SHADOW-1 must **not** start, access patient data, or be represented as submission-ready until all hard governance and statistical blockers in the activation matrix are closed with named owners and signed evidence.

The current production platform being healthy does **not** establish clinical validity, regulatory approval, or Gate 2A success.

Consultant radiologist sign-off remains mandatory. `auto_clear` remains `false`. No autonomous clinical clearance is claimed.

---

## 5. Hygiene

These documents are newly created for this pack. They have not been committed or pushed. The working tree contains other modified and untracked files; no release commit or submission package should be assumed until that state is explicitly resolved and approved.

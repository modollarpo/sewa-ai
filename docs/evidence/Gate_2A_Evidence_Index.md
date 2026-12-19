# Gate 2A — Evidence Index

**Document status:** Working evidence inventory. Not a validation report, not a signed lock record, and not evidence of clinical validity.  
**Prepared:** 2026-12-18  
**Repository baseline:** branch `main`, commit `6b5d472c9d8491d8f3f2af2f75db7467bc8a78d9`  
**Marking:** **FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.**

---

## 1. Purpose

This index records what Gate 2A evidence exists now, what is only reported in work-state documentation, and what is still missing before Gate 2A can be considered closed.

Gate 2A target, as written in `deliverables/business_plan/Gate_2A_Calibration_Test_and_Lock_Protocol.md`:

- independent, patient-disjoint, non-CQ500/non-RSNA adult NCCT cohort;
- `N >= 500`, `>= 100` ICH+, `>= 400` ICH−;
- event-driven accrual of `>= 164` analysable ICH-positive cases, planned 200;
- `>= 2` blinded Consultant Radiologists with third-reader adjudication;
- locked `lambda_v3`, `T_v3`, `tau_ood_v3`, `tau_epi_v3`;
- sensitivity point estimate `>= 95.0%` with lower bound `>= 88.0%`;
- specificity point estimate `>= 70.0%` with lower bound `>= 64.0%`;
- study AUROC point estimate `>= 0.90` with lower bound `>= 0.86`;
- CPU latency `< 2.0 s/study`;
- independent biostatistician verification.

Point estimates and lower bounds are distinct. Lower-bound method and sample size remain subject to signed SAP.

---

## 2. Evidence status legend

| Status | Meaning |
|---|---|
| **Verified now** | Observed directly during preparation of this index. |
| **Repo evidence** | Source/test/document exists in the repository; not equivalent to signed validation. |
| **Reported** | Stated in `AGENTS.md` work state but not re-fetched here. |
| **Open** | Required evidence not found or not yet generated. |
| **Not met** | Available measured result does not satisfy Gate 2A criterion. |

---

## 3. Available evidence inventory

| ID | Evidence item | Observation | Source / path | Status | Limitation |
|---|---|---|---|---|---|
| E-01 | Current repository baseline | `main` at `6b5d472c9d8491d8f3f2af2f75db7467bc8a78d9`; production-hardening commits are ancestors including `52cf4ef` | `git log`, `git rev-parse HEAD` | **Verified now** | Working tree is dirty; no release commit/tag has been created for this pack. |
| E-02 | Public backend health | `status: healthy`, `version: 2.4.1`, DB/Redis/triage true, socket `0`, timestamp `2026-12-18T14:22:47.179Z` | `https://api.sewaxai.health/health` | **Verified now** | Service health only. |
| E-03 | Service inventory | 14 services reported operational at `2026-12-18T14:23:25.258Z` | `https://api.sewaxai.health/api/v1/status/services` | **Verified now** | Coarse public status; no per-pod digests. |
| E-04 | AI health proxy | Triage healthy at `2026-12-18T14:23:39.597Z`; mammography healthy at `14:23:39.600Z`; retinal healthy at `14:23:39.690Z` | `/api/v1/ai/{engine}/health` | **Verified now** | Proxy does not expose detailed triage safety fields. |
| E-05 | Detailed triage runtime state | Live pod `/health`: `backend=onnx-fp32-cpu`, `feature_dim=1280`, `embedding_output=embedding`, `rmd_active=true`, `conformal_calibrated=true`, `adabn_active=false`, `v3_lock=unlocked`, `not_for_clinical_use=true`; also `safety_degraded=true`, `shadow_mode_runtime_ready=false`, `head_only_mc=checkpoint_missing` | Live pod `sewa-triage-b57bfdcfc-7qhc7`; [`production_baseline_2026-12-18.json`](production_baseline_2026-12-18.json) | **Verified now** | Head-only MC checkpoint `/models/triage_v2.4.1.pt` is missing; v3/epistemic routing remains fail-closed. |
| E-06 | Triage test suite | `python -m pytest ai-services/triage/tests -q` → **50 passed, 3 warnings** | Local test run, 2026-12-18 | **Verified now** | Warnings are third-party deprecation/legacy ONNX export warnings. |
| E-07 | Gate 2A lock generator tests | `python -m pytest ai-services/triage/tests/test_gate_v3_calibration_lock.py -q` → **3 passed, 1 warning** | `ai-services/triage/tests/test_gate_v3_calibration_lock.py` | **Verified now** | Unit tests only; no real qualifying cohort has been locked. |
| E-08 | Lock generator implementation | Enforces study-disjoint split; computes `lambda_v3`, `T_v3`, `tau_ood_v3`, `tau_epi_v3`; emits `locked` only if `N_eval>=500`, `N_pos>=100`, sensitivity `>=0.95`, specificity `>=0.70` | `validation/prototype_25d/gate_v3_calibration_lock.py` | **Repo evidence** | Does not itself prove clinical validity; no signed lock output present. |
| E-09 | Lock template | `status: pending_lock`, all thresholds `TBD`, `manifest_sha256: TBD`, `container_image_digest: TBD` | `validation/models/calibration/gate_v3_lock.template.json` | **Verified now** | Loader must reject this template; it is not a lock. |
| E-10 | Locked endpoint fail-closed behaviour | `/triage/study-v3-locked` returns `status: blocked`, `route_to_review: true`, `auto_clear: false`, `thresholds_locked: false` and `no_lock_manifest` with a synthetic CT/Head request | [`locked_endpoint_2026-12-18/study_v3_locked_blocked_response.json`](locked_endpoint_2026-12-18/study_v3_locked_blocked_response.json) | **Verified now / archived** | Isolated FastAPI `TestClient` capture used demo weights; proves the fail-closed branch, not a production v3 lock. |
| E-11 | 2.5D prototype results | CQ500: 486 studies, 3,884 slices, 202 positives, 284 negatives | `validation/prototype_25d/v3_25d_prototype_results.json` | **Verified now** | CQ500 is explicitly not a qualifying Gate 2A cohort. Script/results are untracked. |
| E-12 | Local 2.5D prototype performance | Consecutive 3-slice window: AUROC `0.7581`; at ≥95% sensitivity, sensitivity `0.9505`, specificity `0.1549`, PPV `0.4444`. Temperature-scaled window: AUROC `0.7563`; at ≥95% sensitivity, sensitivity `0.9505`, specificity `0.1514`, PPV `0.4434` | `validation/prototype_25d/v3_25d_prototype_results.json` | **Not met** | Specificity and AUROC far below Gate 2A targets; no lower-bound analysis. |
| E-13 | Production calibration artefact hashes | Live share: `site_calibration.json` SHA-256 `6b61c2648cad412ad880895067e79bd1c25ce43387bbedc425fd94b5b1dff6f7`; `ood_reference.npz` SHA-256 `355545d300dc5058a6c382c6149d559c81aba486b7b29f1201d8016b5bab22ac`; `model_registry.json` SHA-256 `a95e4ef52ca5b167098c4536eb26740161648e562b183071030a1cf560c0e256` | `sha256sum` inside triage pod; [`production_baseline_2026-12-18.json`](production_baseline_2026-12-18.json) | **Verified now** | Hashes are from the mounted Azure `models` share. Registry records `backend=onnx-fp32-cpu`, `artifact=triage_v2.4.1_emb.onnx`, `feature_dim=1280`. |
| E-14 | Local ONNX cache discrepancy — resolved | Live share: `triage_v2.4.1_emb.onnx` 18,674,750 bytes, SHA-256 `43f610c9463f2516d3aedf61ad467a892efbac6c852fd622754a2b386d1b11a2`, outputs `logits[0,14]` and `embedding[0,1280]`; flat `triage_v2.4.1.onnx` 6,021,306 bytes, SHA-256 `7fc5f6c905a8071d510487df6c3dd17144f00c97a139113dd0e668eb0f501fc9`, output `logits[0,10]`. The stale local flat cache copy was replaced with the production flat artefact. | ONNX graph inspection and pod-side `sha256sum`; [`production_baseline_2026-12-18.json`](production_baseline_2026-12-18.json) | **Resolved / verified now** | Local scratch cache now matches production. The 1280-d embedding model is a distinct artefact, not a mislabelled flat model. |
| E-15 | Gate 2A protocol | Defines cohort, reference standard, thresholds, lock sequence, CI/biostatistician/sponsor roles and G6 endpoint-propagation guard | `deliverables/business_plan/Gate_2A_Calibration_Test_and_Lock_Protocol.md/.docx/.pdf` | **Repo evidence** | Protocol exists; no signed SAP or executed lock. |
| E-16 | Live UI captures | `worklist.png` and `ai-result.png` present | `frontend/public/screenshots/` | **Verified now (local/shadow engineering capture)** | Engineering screenshots against seeded shadow stack; not clinical evidence. Production intentionally has no test/demo user accounts pre-commercial, so no live-prod UI fail-closed screenshot was captured; no production auth data was mutated. Runtime fail-closed evidence is E-24 (live-prod locked endpoint). Any future UI capture must use an explicitly approved local/isolated test environment. |
| E-17 | EHR / PACS code paths | Per-tenant MLLP routing, DICOM Part 10 Basic Text SR STOW-RS and FHIR retry code present | `backend/src/services/hl7Service.ts`, `pacsService.ts`, `fhirSyncWorker.ts` | **Repo evidence** | Raw MLLP ACK / Orthanc STOW-RS logs are not archived in the repository. |
| E-18 | Deployment image references and runtime digests | All application deployments verified on `main-6b5d472c`; six digest-pinned with approval; ACR index digests captured for 11/11 tags; per-pod Kubernetes imageIDs captured. All 24 pods share the same amd64 application manifest as their ACR tag digest | `kubectl`, `az acr manifest show`/`show-metadata`; [`production_baseline_2026-12-18.json`](production_baseline_2026-12-18.json) | **Verified now / resolved** | Differing index digests are attestation artifacts; no application code drift found. |
| E-19 | CI/CD green runs | Runs `50091533643` and `50091533562` both completed `success` at HEAD `6b5d472c`; metadata, job conclusions and full logs archived | [`ci_green_2026-12-18/`](ci_green_2026-12-18/README.md) | **Verified now / archived** | Logs are a GitHub evidence copy; they do not create a release commit/tag for this pack. |
| E-20 | Backend integration-test evidence | `npm --prefix backend test -- --runInBand ...hl7MllpRouting...pacsService...fhirSyncWorker...` → exit `0`, 3 suites / 6 tests passed; MLLP `MSA|AA`, STOW-RS multipart POST and FHIR retry assertions archived | [`integration_tests_2026-12-18/`](integration_tests_2026-12-18/README.md) | **Verified now / archived** | Automated repository tests, not a live Trust EHR/PACS integration. |
| E-21 | Locked-endpoint fail-closed response (synthetic TestClient) | Synthetic request blocked with `auto_clear: false`, `route_to_review: true`, `thresholds_locked: false`, `no_lock_manifest` | [`locked_endpoint_2026-12-18/study_v3_locked_blocked_response.json`](locked_endpoint_2026-12-18/study_v3_locked_blocked_response.json) | **Verified now / archived** | Isolated FastAPI TestClient (demo backend in test); proves fail-closed branch, not a production lock. |
| E-24 | Locked-endpoint fail-closed response (live prod service) | Live production triage service via port-forward returned `auto_clear: false`, `route_to_review: true`, `thresholds_locked: false`, `no_lock_manifest`, `backend=onnx-fp32-cpu`, `demo_mode=false` | [`locked_endpoint_2026-12-18/live_prod_study_v3_locked_blocked_response.json`](locked_endpoint_2026-12-18/live_prod_study_v3_locked_blocked_response.json) | **Verified now / archived** | Confirms deployed service fail-closed; does not lock v3 or activate thresholds. |
| E-22 | Live shadow MLLP ACK | Real compiled backend `sendHL7ORU` sent MLLP-framed ORU^R01 to live shadow listener and received `MSA|AA` with matching message control ID | [`shadow_integration_2026-12-18/live_mllp_ack_capture.json`](shadow_integration_2026-12-18/live_mllp_ack_capture.json) | **Verified now / archived** | Shadow listener only; not a Trust RIS/EHR integration. |
| E-23 | Live shadow Orthanc STOW-RS | Real compiled backend Basic Text SR STOW-RS POST stored in live Orthanc; HTTP 200 application/dicom+json and Orthanc study confirmed | [`shadow_integration_2026-12-18/live_orthanc_stow_rs_capture.json`](shadow_integration_2026-12-18/live_orthanc_stow_rs_capture.json) | **Verified now / archived** | Shadow Orthanc only; auth disabled in isolated namespace; not a Trust PACS integration. |

---

## 4. Gate 2A criteria assessment

| Criterion | Target | Best available measured evidence now | Assessment |
|---|---|---|---|
| Qualifying cohort | Independent, patient-disjoint, non-CQ500/non-RSNA, `N>=500`, `>=100` ICH+ | CQ500 prototype uses 486 studies, 202 positives, and is explicitly excluded from the qualifying cohort definition | **Not met** |
| Blinded reference standard | `>=2` blinded Consultant Radiologists, third-reader adjudication | No qualifying cohort adjudication evidence found | **Open** |
| Lock before unblinding | Pre-locked `lambda_v3`, `T_v3`, `tau_ood_v3`, `tau_epi_v3`, signed manifest | Template is `pending_lock`; all thresholds `TBD`; no signed `gate_v3_lock.json` | **Not met** |
| Sensitivity | Point estimate `>=95.0%`, LB `>=88.0%` | Prototype at ≥95% sensitivity reached point estimates `0.9505`, but on ineligible CQ500 data and without required LB | **Not sufficient** |
| Specificity | Point estimate `>=70.0%`, LB `>=64.0%` | Prototype specificity `0.1514`–`0.1549`; at v2a1 λ `0.257` in temperature-scaled window | **Not met** |
| AUROC | Point estimate `>=0.90`, LB `>=0.86` | Prototype AUROC `0.7581` / `0.7563` on CQ500 | **Not met** |
| CPU latency | `<2.0 s/study` | No qualifying cohort latency measurement found | **Open** |
| Independent biostatistician | Signed verification | Named biostatistician not appointed/signed | **Open** |
| Lower-bound method | Fixed in signed SAP | Gate 2A protocol explicitly leaves Wilson/Clopper–Pearson/bootstrap choice to SAP | **Open** |
| Endpoint sign-off | CI + biostatistician + sponsor | S1 recommended but unsigned | **Open** |

**Conclusion:** Gate 2A is **not closed**. The current evidence demonstrates a working lock pipeline and fail-closed runtime, not a validated v3 lock or successful Gate 2A performance.

---

## 5. Evidence to capture next

1. **Production artefact identity — captured 2026-12-18**
   - SHA-256 of `triage_v2.4.1_emb.onnx`, `triage_v2.4.1.onnx`, `site_calibration.json`, `ood_reference.npz` and `model_registry.json` from the pod-mounted Azure `models` share.
   - ONNX graph proof: `embedding[0,1280]` and `logits[0,14]` on the active model.
   - Local scratch flat ONNX cache reconciled with the production flat artefact.
   - ACR index digests captured for all 11 application tags; remaining: signed `gate_v3_lock.json` hash when it exists.

2. **Runtime state — captured 2026-12-18**
   - Full triage pod `/health` JSON is archived in `production_baseline_2026-12-18.json`.
   - AKS deployment image references were verified as `main-6b5d472c`; six were digest-pinned with approval. Per-pod Kubernetes imageIDs and ACR index digests for 11/11 application tags are archived. All 24 pods resolve to the same amd64 application manifest as their ACR tag digest; release identity is resolved.
   - Locked-endpoint block response and CI/CD green run logs archived during this batch.
   - New gap: supply `/models/triage_v2.4.1.pt` so `head_only_mc` can become measurable, or keep all v3/epistemic routing fail-closed.

3. **Integration evidence**
   - Automated MLLP ACK, DICOM STOW-RS multipart POST and FHIR retry test outputs archived in [integration_tests_2026-12-18/](integration_tests_2026-12-18/README.md).
   - Live shadow MLLP ACK and live Orthanc STOW-RS captures archived in [shadow_integration_2026-12-18/](shadow_integration_2026-12-18/README.md) (shadow-only; no Trust EHR/PACS). sewa-shadow namespace was deleted 2026-12-19 after evidence was hash-manifested.
   - Live-prod locked-endpoint fail-closed response archived (E-24).
   - Local/shadow engineering UI screenshots remain (E-16). Production intentionally has no test/demo user accounts pre-commercial; no live-prod UI fail-closed screenshot was captured and no production auth data was mutated. Any future UI capture must use an explicitly approved local/isolated test environment.

4. **Gate 2A execution**
   - Hashed cohort manifest with study/patient IDs, exclusions and provenance.
   - Calibration/test partition manifest proving disjointness.
   - Cold-lock timestamp and signature before unblinding.
   - Raw scores, labels, uncertainty values, RMD values and latency timings.
   - Independent biostatistician report and signed SAP.

---

## 6. Claims boundary

- Do not call CQ500 prototype results “Gate 2A validation”.
- Do not import `lambda=0.0298`, supremum `0.0753`, CQ500 temperature `T=2.426`, RMD `52.05` or FNR `3.70%` as v3-locked values.
- Do not describe AdaBN, RMD, conformal or head-only MC as independently validated clinical gates.
- Do not describe HU masking as a measured performance benefit; the mask-only delta is not significant and bone-gradient leakage is unmeasured.
- Do not represent any output as autonomous clearance. Consultant radiologist sign-off remains mandatory.

Every artifact retains: **FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.**

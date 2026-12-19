# SEWA-SHADOW-1 — Activation Readiness Matrix

**Document status:** Working tracker. Not a signed approval, not a submission pack, and not evidence of clinical validation.  
**Prepared:** 2026-12-18  
**Repository baseline:** branch `main`, commit `6b5d472c9d8491d8f3f2af2f75db7467bc8a78d9`  
**Protocol position:** RC1 is the protocol base. RC2 is a working draft only and is not canonical or submitted.  
**Marking:** **FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.**

---

## 1. How to read this matrix

- **Verified now** — observed from the current repository or a live public endpoint during preparation of this pack.
- **Repo evidence** — present in source/tests/docs but not equivalent to a signed regulatory or clinical approval.
- **In progress / TBD** — activity or document exists, but the required signed outcome is not evidenced.
- **Not evidenced** — no acceptable evidence was found in the current repository.
- **Hard blocker** — study activation is not permitted until this row is closed.

Unknown owners, dates, registrations, signatures and appointments are deliberately left as `TO BE APPOINTED` or `TBD`.

---

## 2. Master matrix

| # | Item | Status | Evidence / source in current repo or live check | Owner | Sign-off required | Hard blocker? | Notes / next action |
|---:|---|---|---|---|---|---|---|
| 1 | Production backend availability | **Verified now** | `https://api.sewaxai.health/health` returned `status: healthy`, `version: 2.4.1`, `timestamp: 2026-12-18T14:22:47.179Z`; DB/Redis/triage booleans true, socket `0` | Sponsor / Technical owner `TO BE APPOINTED` | Ops release record | No | Technical availability only; not clinical validation. |
| 2 | Service inventory operational | **Verified now** | `https://api.sewaxai.health/api/v1/status/services` returned 14 operational services at `2026-12-18T14:23:25.258Z` | Technical owner `TO BE APPOINTED` | Ops release record | No | Public status is coarse-grained; capture pod-level evidence for submission. |
| 3 | AI service health proxy | **Verified now** | Triage, mammography and retinal health endpoints returned healthy at `2026-12-18T14:23:39Z`; see Gate 2A Evidence Index | Technical owner `TO BE APPOINTED` | Ops release record | No | Backend proxy does not expose detailed triage safety state. |
| 4 | Fail-closed runtime posture in repo | **Verified now / corrected** | `azure/k8s/configmap.yaml` sets `FAIL_CLOSED_ON_MISSING_MODEL: "true"` and its comment now reflects the live 1280-d embedding model, mounted calibration refs and missing v3 lock; triage tests `50 passed`; gate-lock tests `3 passed` | Technical owner `TO BE APPOINTED` | Independent code review | No | ConfigMap comment reconciled on 2026-12-18; deployment of comment-only change not required for runtime behaviour. |
| 5 | Consultant radiologist sign-off enforcement | **Repo evidence** | `backend/src/__tests__/signoffEnforcement.test.ts`; report controller/route gating and DB constraint referenced in `AGENTS.md` work state | Sponsor / Clinical safety owner `TO BE APPOINTED` | Named CI + Trust CSO | **Yes** | Re-run backend test suite in a configured CI environment and archive output. Hardware PKI smartcard signing remains architectural, not verified here. |
| 6 | No autonomous clearance | **Verified now / archived** | Synthetic and live-prod `/triage/study-v3-locked` responses show `auto_clear: false`, `route_to_review: true`, `thresholds_locked: false`, `no_lock_manifest` (live: `backend=onnx-fp32-cpu`, `demo_mode=false`); see `../evidence/locked_endpoint_2026-12-18/` | Clinical safety owner `TO BE APPOINTED` | Named CI + sponsor | **Yes** | Production intentionally has 0 user accounts pre-commercial; no prod UI screenshot was captured and no prod auth data was mutated. Runtime fail-closed evidence is the archived live-prod locked-endpoint response. Any future UI capture must use an explicitly approved local/isolated test environment. |
| 7 | RC1 protocol base | **Repo evidence** | `docs/clinical/SEWA_SHADOW_1_Clinical_Study_Protocol_Master.md` | Sponsor `TO BE APPOINTED` | Sponsor | No | Preserve as base unless a controlled amendment is approved. |
| 8 | RC2 protocol status | **Working draft only** | `deliverables/business_plan/SEWA_SHADOW_1_Clinical_Study_Protocol_v2_0_RC2.docx/.pdf` | Sponsor `TO BE APPOINTED` | CI + biostatistician + sponsor | **Yes** | Do not submit or describe as canonical before endpoint/SAP sign-off. |
| 9 | Named Chief Investigator, FRCR | **TO BE APPOINTED** | Placeholder-only language in protocol/submission docs; e.g. `docs/clinical/submission_pack/SEWA_AI_Clinical_Validation_Study_Master_Dossier.md` | Sponsor / host Trust `TO BE APPOINTED` | HRA/REC + host Trust | **Yes** | No invented name, degree, employer, GMC number or affiliation may be inserted. |
| 10 | Named independent biostatistician | **TO BE APPOINTED** | Engagement scoped in `docs/outreach/proposal_2_methodology_and_trials.md`; role listed in `docs/qms/QMS-06_Registers_and_Traceability_Matrix.md` | Sponsor / academic partner `TO BE APPOINTED` | Sponsor + CI | **Yes** | Must sign SAP, sample size, endpoint method and lock. |
| 11 | Signed SAP | **TBD / unsigned** | `docs/clinical-dossier/03_Statistical_Analysis_Plan.md`; `deliverables/business_plan/Gate_2A_Calibration_Test_and_Lock_Protocol.md` defines open decisions | Independent biostatistician `TO BE APPOINTED` | CI + biostatistician + sponsor | **Yes** | Fix interval method, analysis populations, missing/unreadable handling, multiplicity and DB lock procedure. |
| 12 | Endpoint choice S1/S2/S3 | **S1 recommended but unsigned** | Gate 2A protocol §4.2: S1 co-primary lower-bound gates are Sens LB ≥88.0%, Spec LB ≥64.0%, AUROC LB ≥0.86; point estimates descriptive only | Independent biostatistician `TO BE APPOINTED` | CI + biostatistician + sponsor | **Yes** | Do not propagate S1 wording to plan/deck/NIHR until signed. |
| 13 | Gate 2A / S1 sample-size reconciliation | **Documented but SAP not locked** | Gate 2A protocol §3: `N≥500`, patient-disjoint, non-CQ500/non-RSNA, ≥100 ICH+, ≥400 ICH−; event-driven accrual ≥164 analysable ICH positives, planned 200, ≈1,200–1,500 total | Independent biostatistician `TO BE APPOINTED` | Signed SAP | **Yes** | Do not quote a simplified positive-count rule outside the signed SAP. |
| 14 | IRAS 372596 position | **In progress; approval not evidenced** | `docs/SEWA_AI_Master_Dossier_v2.0_Integrated.md`; `docs/SEWA_AI_NHS_Trust_Pack_v2.0.md`; `docs/nhs_cover_sheet.md` | Sponsor / R&A lead `TO BE APPOINTED` | HRA/REC | **Yes** | Capture current IRAS status and application version before submission. |
| 15 | HRA approval | **Not evidenced** | Repository records approvals as pending/planned; no approval letter or decision evidence found | Sponsor / R&A lead `TO BE APPOINTED` | HRA | **Yes** | Required before patient data access under research pathway. |
| 16 | REC / ethics opinion | **Not evidenced** | Protocol/submission docs reference REC via IRAS; no favourable opinion evidence found | Named CI + sponsor `TO BE APPOINTED` | REC | **Yes** | No submission date, outcome or IRAS decision may be inferred. |
| 17 | MHRA documented position | **Not evidenced** | `docs/clinical-dossier/01_Regulatory_Strategy.md`; `docs/clinical/LR1_MHRA_Sandbox_EOI_Form_COMPLETED.md` show intent/engagement, not a decision | Regulatory lead `TO BE APPOINTED` | MHRA | **Yes** | Record exact device classification/NoO/sandbox position once issued. |
| 18 | CAG Section 251 determination | **Unresolved documentation conflict** | `docs/governance/dsa-template.md` states Section 251 not required for retrospective audit/development; `docs/clinical/submission_pack/Pillar_1_HRA_REC_Ethics/DOC-02_Section_251_and_Informed_Consent_Waiver_Application.*` exists | R&A / Caldicott lead `TO BE APPOINTED` | CAG / REC / Trust IG | **Yes** | Resolve by written determination; do not assume either position. |
| 19 | NHS Trust LOI(s) | **Not evidenced** | Trust pack and outreach docs exist; no signed LOI found | Business development / sponsor `TO BE APPOINTED` | Named Trust | **Yes** | Gate 2B requires signed LOI; archive signed copy. |
| 20 | Site PIs and capability/capacity | **TO BE APPOINTED** | Placeholder site roles in clinical submission documents | Host Trust `TO BE APPOINTED` | Trust R&D | **Yes** | Include scanner profile, case flow, reading capacity and named PI. |
| 21 | Per-Trust DPIA / DSA sign-off | **Open** | `docs/governance/dpia-001.md` and `dsa-template.md` exist; per-Trust signed versions not evidenced | Trust IG / Caldicott `TO BE APPOINTED` | Each Trust | **Yes** | Central draft is not a per-site approval. |
| 22 | Insurance / indemnity | **Not evidenced** | No certificate or signed indemnity arrangement found | Sponsor / Finance `TO BE APPOINTED` | Sponsor + Trust | **Yes** | Archive certificate and coverage scope. |
| 23 | ISRCTN registration | **Not evidenced** | `docs/clinical-dossier/03_Statistical_Analysis_Plan.md` states registration is to occur before study commencement | Sponsor / CI `TO BE APPOINTED` | ISRCTN | **Yes** | Registration ID and date are TBD. |
| 24 | PPIE evidence | **Not complete** | `docs/clinical-dossier/10_PPIE_Health_Inequalities.md` states formal PPIE activities are yet to commence | PPIE lead `TO BE APPOINTED` | Sponsor / REC | **Yes** | Archive terms of reference, meeting notes and patient-facing materials when available. |
| 25 | D1–D16 decision register closure | **Not evidenced** | Decision register not identified in current pack sources | Sponsor / QMS `TO BE APPOINTED` | Sponsor | **Yes** | Provide signed decision register with owners and dates. |
| 26 | Independent Gate 2A cohort manifest | **Open** | Gate 2A protocol specifies non-CQ500/non-RSNA, patient-disjoint cohort; no qualifying cohort manifest found | Sponsor / data provider `TO BE APPOINTED` | Independent biostatistician | **Yes** | Freeze hashed study IDs, exclusions and provenance before calibration. |
| 27 | Signed `gate_v3_lock.json` | **Not present** | `validation/models/calibration/gate_v3_lock.template.json` has `status: pending_lock` and all threshold values `TBD`; loader rejects it | Technical owner + biostatistician `TO BE APPOINTED` | CI + sponsor | **Yes** | `lambda_v3`, `T_v3`, `tau_ood_v3`, `tau_epi_v3` remain TBD until valid signed lock. |
| 28 | Locked v3 endpoint runtime state | **Verified now / archived** | Live triage pod `/health`: `v3_lock.exists=false`, `status=unlocked`, `locked=false`, `reason=no_lock_manifest`; `v3_locked_routing_ready=false`; synthetic blocked response archived in `../evidence/locked_endpoint_2026-12-18/` | Technical owner `TO BE APPOINTED` | Named CI + sponsor | **Yes** | Full pod health JSON and locked-endpoint block response are now in the evidence pack. |
| 29 | Production model/calibration hashes | **Verified now** | Live pod-mounted share: `triage_v2.4.1_emb.onnx` SHA-256 `43f610...b11a2` with `embedding[0,1280]`; flat model `7fc5f6...501fc9`; calibration hashes match local refs; registry `onnx-fp32-cpu`, `feature_dim=1280` | Technical owner `TO BE APPOINTED` | Independent reviewer | No | Raw snapshot in `docs/evidence/production_baseline_2026-12-18.json`. |
| 30 | Gate 2A CPU latency `<2.0s/study` | **Not evidenced on qualifying cohort** | Gate 2A protocol defines target; prototype results do not record latency | Technical owner `TO BE APPOINTED` | Independent biostatistician / reviewer | **Yes** | Measure on the locked pipeline and archive raw timings. |
| 31 | Evidence/VDR archive for integration tests | **Partial - shadow archived** | Automated tests (`../evidence/integration_tests_2026-12-18/`) and live shadow captures (`../evidence/shadow_integration_2026-12-18/`) archived: real backend MLLP ORU^R01 -> shadow listener `MSA|AA`; real backend STOW-RS Basic Text SR stored in Orthanc HTTP 200 | Technical owner `TO BE APPOINTED` | Sponsor / reviewer | No | Live Trust EHR/PACS integration evidence remains open. Shadow captures were archived before cleanup; `sewa-shadow` namespace deleted 2026-12-19 after evidence was hash-manifested. |
| 32 | `sewa-shadow` cleanup | **Done (2026-12-19)** | Shadow MLLP/STOW-RS evidence archived and hash-manifested in `../evidence/shadow_integration_2026-12-18/`; namespace deleted with explicit approval after capture | Technical owner `TO BE APPOINTED` | Ops | No | Do not recreate unless new shadow evidence is needed; shadow evidence is not Trust EHR/PACS evidence. |
| 33 | Head-only MC checkpoint availability | **Not available — new live gap** | Live pod `/health`: `head_only_mc.status=checkpoint_missing`, `checkpoint=/models/triage_v2.4.1.pt`, `not_for_routing=true` | Technical owner `TO BE APPOINTED` | Named CI + sponsor | **Yes** | Provide the real checkpoint on the mounted share or keep all v3/epistemic routing fail-closed. Do not treat head-only MC as measured/active. |
| 34 | Safety readiness posture | **Degraded — verified now** | Live pod `/health`: `safety_degraded=true`, `shadow_mode_runtime_ready=false`, `v3_locked_routing_ready=false`, `not_for_clinical_use=true` | Clinical safety owner `TO BE APPOINTED` | Named CI + sponsor | **Yes** | Do not represent production runtime as shadow-mode-ready until these flags are true with archived evidence. |
| 35 | Image identity / manifest digests | **Verified / resolved** | ACR index digests captured for all 11 app tags; per-pod Kubernetes imageIDs captured; six deployments digest-pinned with approval, all rollouts successful. All 24 pods share the same amd64 application manifest as their ACR tag digest; differing index digests are attestation artifacts | Technical owner `TO BE APPOINTED` | Independent reviewer | No | Record the digest-resolution evidence in VDR. No further deployment required; no code drift found. |
| 36 | Local ONNX scratch cache | **Resolved** | Local flat ONNX was a stale duplicate of the embedding model; replaced from the production share and now SHA-256 matches `7fc5f6...501fc9` | Technical owner `TO BE APPOINTED` | Independent reviewer | No | No further action; recorded in production evidence snapshot. |
| 37 | CI/CD green-run evidence | **Verified now / archived** | Runs `50091533643` and `50091533562` completed `success` at HEAD `6b5d472c`; metadata, job conclusions and full logs archived in `../evidence/ci_green_2026-12-18/` | Technical owner `TO BE APPOINTED` | Independent reviewer | No | Evidence copy only; no commit/tag was created for this readiness pack. |

---

## 3. Hard activation gate

Activation is not permitted while any `Hard blocker? = Yes` row remains open.

At present, the platform is technically live, but the study is **not activation-ready**. The critical path is governance/statistical sign-off plus an independent cohort and signed v3 lock — not additional feature development.

---

## 4. Evidence integrity rules

- No invented names, dates, degrees, employers, GMC numbers, registrations, approvals, insurance positions or MHRA/CAG determinations.
- No v2a1/CQ500 threshold may be presented as a v3-locked threshold.
- No S1 endpoint wording may be propagated to external documents until CI, independent biostatistician and sponsor sign-off.
- No output may be represented as autonomous clearance or validated clinical decision support.
- Every artifact retains: **FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.**

# SEWA AI Gateway — Hardware Concept Pack (Repo-Aligned)

**Status:** Concept / pre-prototype. Not a production design, not a manufacturing drawing, not regulatory approval, and not clinical validation.
**Prepared:** 2026-12-20
**Marking:** **FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.**

## What this pack is

An enterprise-grade, achievable **concept** package for a hospital-deployable SEWA AI Gateway appliance. It is aligned to the current SEWA codebase and deployment reality (CPU-first ONNX runtime, fail-closed safety, mandatory consultant radiologist sign-off). It is intended for engineering planning, vendor briefing, and controlled design iteration.

## Use these files

| File | Purpose | Status |
|---|---|---|
| `SEWA_AI_Gateway_Product_Design_Engineering_Dossier_V1.1_repo_aligned.docx` | Main engineering/product dossier (repo-aligned). | Use this as the briefing document. |
| `SEWA_AI_Gateway_Architecture_v1_repo_aligned.svg` | Honest system/workflow architecture (replaces over-claiming AI diagrams). | Concept architecture; no certification claims. |
| `SEWA_AI_Gateway_Internal_Layout_v1_concept.svg` | Clean internal layout (CPU-first V1, optional GPU bay). | Concept illustration only — **not for manufacture**. |
| `SEWA_AI_Gateway_External_Concept_v1.svg` | Front/rear external concept (desktop + rack variant note). | Concept illustration only — no CE/UKCA/approval marks. |
| `../..\Downloads\SEWA_AI_Gateway_Product_Design_Engineering_Dossier_V1(1).docx` | Original uploaded draft (source). | Keep as source; prefer V1.1. |

## Do NOT use / do NOT claim

- No CE/UKCA, MHRA approval, FDA clearance, ISO 27001 certification, Cyber Essentials Plus certification, DCB0129 "verified", DTAC "completed", or SaMD class claims.
- No "autonomous diagnosis", no "auto-clear", no "replaces radiologist". `auto_clear=false`; consultant radiologist sign-off is mandatory.
- No `ONNX INT8` deployed-runtime claim as current fact. Current deployed triage runtime is `onnx-fp32-cpu` (`demo_mode=false`); INT8 is a target pending ConvInteger/runtime verification.
- No `v3 locked routing ready` claim. `/triage/study-v3-locked` fails closed without a signed `gate_v3_lock.json`; v3 thresholds are `TBD` (no v2a1/CQ500 import).
- No fake drawing numbers/revisions/tolerances/manufacturing approvals on concept art.
- No patient-level data in design artifacts.

## Repo-aligned constraints (must remain true)

- **Runtime (deployed baseline):** triage `backend=onnx-fp32-cpu`, `demo_mode=false`, `feature_dim=1280`, `rmd_active=true`, `conformal_calibrated=true`, `adabn_active=false` (`n_samples_seen=0`), `safety_degraded=true`, `shadow_mode_runtime_ready=false`, `v3_locked_routing_ready=false`, `head_only_mc=checkpoint_missing` (`/models/triage_v2.4.1.pt` absent), `v3_lock=no_lock_manifest`.
- **Safety:** fail-closed locked study path; explicit human review acknowledgement before sign when flagged; report approval requires radiologist/admin sign-off (`backend/src/controllers/reportController.ts`, DB constraint `report_approved_requires_signature`).
- **Integration (implemented in code):** DICOMweb STOW-RS Basic Text SR (`backend/src/services/pacsService.ts`), HL7 v2 ORU^R01 MLLP per-tenant routing (`backend/src/services/hl7Service.ts`).
- **Hardware strategy:** CPU-first V1 (enterprise x86-64, AVX-512/VNNI class) aligned to deployed runtime. Optional discrete GPU only after benchmark/thermal/power/EMC validation for v3+ throughput.

## V1 viable configuration (recommended)

- **Form factor:** Desktop 360 x 300 x 140 mm (concept target), rack kit later.
- **Compute:** 8-16 core x86-64 CPU, 64 GB ECC RAM, 2 TB encrypted NVMe, dual 1/2.5 GbE (PACS + management), TPM 2.0 / Secure Boot.
- **GPU:** None in V1 default; optional PCIe accelerator bay reserved only for validated v3+ configuration.
- **OS/runtime:** Hardened Linux, Docker/containerised services, ONNX Runtime CPU, signed updates, local-first data handling.
- **Clinical role:** Decision support for adult non-contrast head CT ICH triage workflow. Outputs are advisory; radiologist review and sign-off mandatory.

## Next engineering gates (achievable)

1. Freeze intended-use boundary and claims matrix (no autonomous clearance).
2. Benchmark actual SEWA ONNX pipeline CPU-first on two candidate platforms (end-to-end DICOM receive -> result).
3. Confirm DICOM/PACS integration profile with target site (STOW-RS / C-STORE / DIMSE as required).
4. Run thermal/power/soak/security tests on selected BOM.
5. Complete Gate 2A evidence + signed `gate_v3_lock.json` before any locked-routing claim.
6. Only after governance/regulatory pathway is confirmed: pilot evaluation.

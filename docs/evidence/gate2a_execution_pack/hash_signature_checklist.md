# Gate 2A Hash & Signature Checklist (Template)

**Document status:** Working checklist. Not signed.
**Prepared:** 2026-12-19
**Marking:** **FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.**

## A. Before calibration (freeze)

| Item | Artifact | SHA-256 | Owner | Date (UTC) | Signed |
|---|---|---|---|---|---|
| Cohort manifest (hashed IDs only) | `cohort_manifest.csv` | TBD | Data custodian / sponsor | TBD | TBD |
| Split manifest (calibration/eval) | `split_manifest.json` | TBD | Biostatistician / CI | TBD | TBD |
| Exclusion log | `exclusion_log.csv` | TBD | Data custodian / CI | TBD | TBD |
| Reference labels (frozen) | `labels.csv` / DB export hash | TBD | CI / adjudication lead | TBD | TBD |
| Blinded read export | `blinded_reads.csv` | TBD | CI | TBD | TBD |
| Adjudication log | `adjudication_log.csv` | TBD | CI | TBD | TBD |
| Model checkpoint / ONNX | `triage_v3*.onnx` / `.pt` | TBD | Technical owner | TBD | TBD |
| Preprocessing/config | config JSON/YAML | TBD | Technical owner | TBD | TBD |
| Code commit | git SHA | N/A (record SHA) | Technical owner | TBD | TBD |
| Container image digest | ACR digest | N/A (record digest) | Technical owner | TBD | TBD |
| SAP (signed) | PDF/doc | TBD | Independent biostatistician | TBD | TBD |

## B. Lock generation

| Item | Value |
|---|---|
| Generator script | `validation/prototype_25d/gate_v3_calibration_lock.py` |
| Generator script SHA-256 | TBD |
| Command used | TBD |
| Working output path | TBD |
| Candidate/locked manifest SHA-256 | TBD |
| `status` | TBD (`locked` or `pending_lock`) |
| `lambda_v3` | TBD |
| `T_v3` | TBD |
| `tau_ood_v3` | TBD |
| `tau_epi_v3` | TBD |
| N eval / N pos / N neg | TBD |
| Sensitivity / specificity | TBD |
| Independent reproduction matches? | TBD |

## C. Sign-off (required for "signed lock")

| Role | Name | Signature/date | Status |
|---|---|---|---|
| Chief Investigator (FRCR) | TO BE APPOINTED | TBD | BLOCKED |
| Independent biostatistician | TO BE APPOINTED | TBD | BLOCKED |
| Sponsor/technical owner | TO BE APPOINTED | TBD | BLOCKED |
| Clinical safety/CSO (as required) | TO BE APPOINTED | TBD | BLOCKED |

## D. Deployment evidence (only if signed lock approved)

| Item | Evidence |
|---|---|
| Approved change record | TBD |
| File placed on `/models/gate_v3_lock.json` | TBD |
| Runtime `/health` shows `v3_lock.locked=true` | TBD |
| `/triage/study-v3-locked` no longer blocked for valid locked case | TBD |
| Fail-closed evidence retained (pre/post) | TBD |
| No threshold imported from v2a1/CQ500 | Confirmed |

## E. Prohibitions

- Do not sign or deploy a `pending_lock` manifest.
- Do not treat `measured_candidate_thresholds` as locked routing thresholds.
- Do not backfill names/dates/signatures.
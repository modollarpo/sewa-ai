# Gate 2A Lock Runbook (Template)

**Document status:** Working runbook template. Not an executed run. Not a signed lock.
**Prepared:** 2026-12-19
**Marking:** **FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.**

## 0. Preconditions (all required before any lock run)

- [ ] Qualifying cohort manifest frozen (`N>=500`, `>=100` ICH+, `>=400` ICH-), independent, patient-disjoint, non-CQ500/non-RSNA.
- [ ] Provenance attestation signed by data custodian/sponsor representative.
- [ ] Patient/study disjointness check passed (no overlap across calibration/evaluation; no overlap with CQ500/RSNA/prior training-calibration).
- [ ] SAP signed by independent biostatistician + CI + sponsor.
- [ ] Blinded reads completed (`>=2` FRCR) and adjudication completed where required.
- [ ] Reference labels frozen (hash recorded).
- [ ] Model/code/container/calibration-input hashes recorded.
- [ ] Evaluation partition remains blinded until lock inputs are frozen.

If any item is missing: **STOP**. Produce no lock.

## 1. Inputs

- `cohort_manifest.csv` (hashed IDs only)
- `split_manifest.json` (calibration/evaluation assignment, frozen)
- calibration scores/labels/RMD/epistemic arrays (from locked pipeline only)
- evaluation scores/labels arrays (from same locked pipeline)
- model version + commit SHA + container digest + ONNX/SHA256

## 2. Freeze sequence

1. Freeze cohort manifest and split manifest; compute SHA-256.
2. Freeze model/checkpoint/ONNX/config/code hashes.
3. Run calibration-only threshold derivation on calibration partition.
4. Generate candidate lock output in an isolated working directory (not `/models`, not production).
5. Run independent biostatistician verification on inputs/outputs.
6. Obtain CI + biostatistician + sponsor sign-off.
7. Only then copy the signed `gate_v3_lock.json` to the controlled release location.

## 3. Command (template)

```powershell
python validation/prototype_25d/gate_v3_calibration_lock.py `
  --cal-scores <cal_scores.npy> `
  --cal-labels <cal_labels.npy> `
  --cal-rmd <cal_rmd.npy> `
  --cal-epi <cal_epi.npy> `
  --cal-study-ids <cal_study_ids.json> `
  --eval-scores <eval_scores.npy> `
  --eval-labels <eval_labels.npy> `
  --eval-study-ids <eval_study_ids.json> `
  --out <working_dir>/gate_v3_lock.candidate.json `
  --model-version v3-candidate
```

## 4. Mandatory checks after generation

- [ ] Script exits 0 and writes JSON.
- [ ] `status` is `locked` only if Gate 2A criteria pass; otherwise `pending_lock`.
- [ ] `thresholds` are real numbers only when `status=locked`; otherwise `TBD`.
- [ ] `measured_candidate_thresholds` reviewed but **not** deployed as locked thresholds when status is pending.
- [ ] `manifest_sha256` recorded.
- [ ] `eval_metrics` independently reproduced from frozen inputs.
- [ ] No study/patient overlap between calibration and evaluation (script enforces study IDs; patient-level proof also required).
- [ ] No CQ500/RSNA/prior leakage.

## 5. Deployment rule (if and only if signed/locked)

- Do not upload to production before CI + independent biostatistician + sponsor sign-off.
- Upload signed manifest to the controlled model share path expected by runtime only as an approved change.
- Re-check `/health`: `v3_lock.locked=true`, `v3_locked_routing_ready` becomes true only if all other runtime gates are also true.
- Keep `/triage/study-v3-locked` fail-closed evidence before and after.

## 6. Prohibited shortcuts

- No synthetic/random data presented as Gate 2A evidence.
- No reusing CQ500/RSNA as qualifying cohort.
- No copying v2a1/CQ500 thresholds into v3 lock.
- No hand-editing `gate_v3_lock.json` to `locked` without real qualifying evidence.
- No production deployment without explicit approval.
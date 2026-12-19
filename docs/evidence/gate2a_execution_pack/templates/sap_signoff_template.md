# Gate 2A SAP / Sign-off Capture Template

**Document status:** Template only. Not signed. Not approval.
**Marking:** **FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.**

## Study / gate

- Gate: 2A (calibration/test + v3 lock)
- Cohort manifest hash: TBD
- Split manifest hash: TBD
- Protocol/SAP version: TBD
- Model/version under test: TBD
- Commit SHA: TBD
- Container digest: TBD

## Pre-registered decisions (must be completed before lock)

- Primary endpoints: TBD (must match approved Gate 2A protocol/SAP)
- Sensitivity/specificity/AUROC targets and confidence/lower-bound methods: TBD
- Minimum cohort: N>=500, ICH+>=100, ICH->=400
- Independence criteria: non-CQ500/non-RSNA, patient-disjoint: TBD evidence
- Calibration/evaluation split rule: TBD
- Handling missing/unreadable scans: TBD
- Adjudication rule: TBD
- Threshold derivation method (`lambda_v3`, `T_v3`, `tau_ood_v3`, `tau_epi_v3`): TBD
- Failure/stop criteria: TBD

## Sign-off

| Role | Name (real, verified) | Date (UTC) | Signature/approval record |
|---|---|---|---|
| Chief Investigator (FRCR) | TO BE APPOINTED | TBD | TBD |
| Independent biostatistician | TO BE APPOINTED | TBD | TBD |
| Sponsor representative | TO BE APPOINTED | TBD | TBD |
| Clinical safety officer (if required) | TO BE APPOINTED | TBD | TBD |

## Lock decision

- Lock generated: yes/no (TBD)
- `gate_v3_lock.json` SHA-256: TBD
- Status: pending_lock / locked (TBD)
- Any deviation from SAP: TBD
- Deviation approved by: TBD

No autonomous clearance. `auto_clear=false`. Consultant radiologist sign-off remains mandatory.
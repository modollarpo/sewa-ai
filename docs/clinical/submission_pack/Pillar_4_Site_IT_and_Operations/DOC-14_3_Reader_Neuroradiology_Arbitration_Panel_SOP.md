# DOC-14: 3-Reader Neuroradiology Arbitration Panel Standard Operating Procedure

**Document Identifier**: `SEWA-CLIN-SOP-ARB-001`  
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.` (Transitioning to Prospective NHS Clinical Verification)  
**Security Classification**: `OFFICIAL-SENSITIVE / NHS CLINICAL GOVERNANCE & RESEARCH DOSSIER`  
**Governing Study**: `SEWA-SHADOW-1` (Multicenter Prospective Observational Shadow-Mode Clinical Validation)  
**Target Recipient / Authority**: Panel Neuroradiologists, Clinical Investigators, and Study Coordinators  
**Sponsoring Entity**: SEWA AI Health Technologies / Storegrill Inc Ltd  
**Academic & Adoption Partners**: Health Innovation West Midlands (HIWM) & Participating NHS Foundation Trusts  
**Effective Date**: 2026-11-07  
**Version**: 2.0 (Institutional Master Release)

---

## 1. Purpose & Clinical Ground-Truth Definition
This SOP defines the post-hoc gold-standard reading process for establishing definitive ground truth across all examinations enrolled in `SEWA-SHADOW-1`.

---

## 2. Reader Workflow & Blinding

```
                 [Enrolled Study Stack]
                           │
             ┌─────────────┴─────────────┐
             ▼                           ▼
      [Reader 1 (Blinded)]        [Reader 2 (Blinded)]
             │                           │
             └─────────────┬─────────────┘
                           ▼
                  [Automated Comparison]
                           │
           ┌───────────────┴───────────────┐
           ▼                               ▼
    [Concordant Agreement]       [Discordant / Discrepant]
  (Both agree on ICH & subtype)  (Disagreement on bleed or subtype)
           │                               │
           ▼                               ▼
   [Confirmed Truth]             [3-Consultant Panel Review]
                                 (Unblinded panel consensus)
```

1. **Independent Double Reading**: Reader 1 and Reader 2 independently score the presence, volume, compartment (EDH, SDH, SAH, IPH, IVH), and midline shift without access to AI outputs or clinical notes.
2. **Concordance**: When both readers and the original clinical report agree, the finding is confirmed as ground truth.
3. **Panel Arbitration**: If any discrepancy exists:
   - The 3-Consultant Panel convenes to review the full DICOM volume.
   - Panel members have unblinded access to follow-up CT/MRI scans and patient clinical outcomes.
   - A formal majority consensus vote (>= 2 of 3) establishes the final binding reference standard.

---
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`

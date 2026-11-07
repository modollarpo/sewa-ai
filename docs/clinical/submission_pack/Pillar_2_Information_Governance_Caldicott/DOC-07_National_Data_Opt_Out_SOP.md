# DOC-07: National Data Opt-Out (NDOO) Compliance Standard Operating Procedure

**Document Identifier**: `SEWA-GOV-NDOO-001`  
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.` (Transitioning to Prospective NHS Clinical Verification)  
**Security Classification**: `OFFICIAL-SENSITIVE / NHS CLINICAL GOVERNANCE & RESEARCH DOSSIER`  
**Governing Study**: `SEWA-SHADOW-1` (Multicenter Prospective Observational Shadow-Mode Clinical Validation)  
**Target Recipient / Authority**: Trust Information Governance, PACS Administrators, and Clinical Trial Coordinators  
**Sponsoring Entity**: SEWA AI Health Technologies / Storegrill Inc Ltd  
**Academic & Adoption Partners**: Health Innovation West Midlands (HIWM) & Participating NHS Foundation Trusts  
**Effective Date**: 2026-11-07  
**Version**: 2.0 (Institutional Master Release)

---

## 1. Purpose & Scope
This Standard Operating Procedure ensures that patient preferences registered under the NHS National Data Opt-Out (NDOO) policy are strictly respected during the `SEWA-SHADOW-1` study.

---

## 2. Operational Procedure

1. **Daily Opt-Out Sync**: The Trust Information Governance team provides an automated daily hash-list of patients with active NDOO preferences to the secure edge gateway enclave.
2. **Pre-Ingestion Check**: Before any mirrored DICOM study is processed or pseudonymized:
   - The edge parser calculates the SHA-256 hash of the patient's NHS Number.
   - The hash is cross-referenced against the local NDOO hash repository.
3. **Automatic Purge on Match**: If a match is detected:
   - The DICOM study is immediately deleted from the edge queue.
   - A non-identifiable log entry is recorded: `[NDOO_EXCLUSION: study purged]`.
   - Zero pixels or metadata are transmitted to the evaluation cloud.

---
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`

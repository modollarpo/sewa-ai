# DOC-02: Section 251 & Informed Consent Waiver Application

**Document Identifier**: `SEWA-CLIN-CAG-001`  
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.` (Transitioning to Prospective NHS Clinical Verification)  
**Security Classification**: `OFFICIAL-SENSITIVE / NHS CLINICAL GOVERNANCE & RESEARCH DOSSIER`  
**Governing Study**: `SEWA-SHADOW-1` (Multicenter Prospective Observational Shadow-Mode Clinical Validation)  
**Target Recipient / Authority**: Confidentiality Advisory Group (CAG), NHS Health Research Authority (HRA), and Trust Caldicott Guardians  
**Sponsoring Entity**: SEWA AI Health Technologies / Storegrill Inc Ltd  
**Academic & Adoption Partners**: Health Innovation West Midlands (HIWM) & Participating NHS Foundation Trusts  
**Effective Date**: 2026-11-07  
**Version**: 2.0 (Institutional Master Release)

---

## 1. Executive Summary & Legal Framework

This application requests formal approval under **Section 251 of the National Health Service Act 2006** and **Regulation 5 of the Health Service (Control of Patient Information) Regulations 2002** for the temporary processing of identifiable diagnostic imaging data by the NHS Trust edge gateway without individual patient consent.

Alternatively, this document justifies the primary pathway approved by Trust R&D: **Clinical Service Evaluation & Quality Improvement Project** under the governance of the Trust Caldicott Guardian and Data Protection Officer.

---

## 2. Grounds for Consent Waiver Justification

### 2.1 Impracticability of Obtaining Individual Consent
1. **Acuity of Clinical Presentation**: The target cohort comprises emergency department patients presenting with suspected acute stroke, traumatic brain injury, sudden severe headache, or altered consciousness. Over 80% of patients lack immediate capacity or are in severe distress, rendering prospective informed consent impossible prior to emergency CT scanning.
2. **Clinical Urgency**: Delaying emergency head CT to discuss research consent would directly compromise patient clinical safety, violating the NICE 60-minute guideline for acute neuroimaging.
3. **Selection Bias & Public Health Validity**: Requiring consent would systematically exclude the sickest patients (comatose, severe trauma, elderly with dementia), destroying the scientific validity of the clinical validation study.

### 2.2 Absolute Zero Patient Risk (Pure Shadow Mode)
* The investigational software runs entirely in **silent shadow mode**.
* Predictions are never displayed to emergency doctors, triage nurses, or radiologists during the active clinical episode.
* No patient care, treatment, or discharge pathway is modified by the AI.

### 2.3 Minimisation of Identifiable Data & Edge Scrubbing
* Direct identifiers are permanently removed at the hospital firewall inside the Trust DMZ.
* Scans leaving the Trust are cryptographically pseudonymized using salted HMAC-SHA256 hashes.
* Keys are retained exclusively by the Trust Information Governance team.

---

## 3. Public Interest Test & Patient Notification

1. **Substantial Public Interest**: Validating automated triage directly addresses NHS radiologist vacancies and reduces emergency diagnostic delays that cause permanent neurological deficit.
2. **Transparent Public Notification**: Fair processing notices are displayed prominently in the Emergency Department waiting areas and published on the Trust research transparency portal.
3. **National Data Opt-Out**: Any patient registered with the national opt-out is automatically purged at the edge gateway.

---
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`

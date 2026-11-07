# DOC-04: Formal Caldicott Guardian Submission Memorandum

**Document Identifier**: `SEWA-GOV-CALD-001`  
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.` (Transitioning to Prospective NHS Clinical Verification)  
**Security Classification**: `OFFICIAL-SENSITIVE / NHS CLINICAL GOVERNANCE & RESEARCH DOSSIER`  
**Governing Study**: `SEWA-SHADOW-1` (Multicenter Prospective Observational Shadow-Mode Clinical Validation)  
**Target Recipient / Authority**: The Caldicott Guardian, Data Protection Officer, and Head of Information Governance  
**Sponsoring Entity**: SEWA AI Health Technologies / Storegrill Inc Ltd  
**Academic & Adoption Partners**: Health Innovation West Midlands (HIWM) & Participating NHS Foundation Trusts  
**Effective Date**: 2026-11-07  
**Version**: 2.0 (Institutional Master Release)

---

## 1. Submission Overview & Purpose

This memorandum provides the formal submission for Caldicott Guardian approval of the prospective observational study `SEWA-SHADOW-1`. It systematically evaluates the project against all **8 Caldicott Principles**.

---

## 2. Compliance Evaluation: The 8 Caldicott Principles

| Caldicott Principle | Implementation in SEWA-SHADOW-1 | Status |
| :--- | :--- | :---: |
| **1. Justify the purpose(s)** | Purpose is evaluating diagnostic safety and latency reduction in acute emergency head CT, addressing regional consultant radiologist shortages (29% UK deficit). | **COMPLIANT** |
| **2. Don't use personal confidential data unless necessary** | No direct patient identifiable data is transmitted outside the Trust. Identifiers are scrubbed at the edge gateway inside the Trust firewall. | **COMPLIANT** |
| **3. Use the minimum necessary personal confidential data** | Only raw pixel matrices and technical acquisition metadata (kVp, slice thickness, reconstruction kernel) are processed. Patient Name, NHS Number, DOB, and Address are permanently stripped. | **COMPLIANT** |
| **4. Access on a strict need-to-know basis** | In-hospital edge gateway is accessible only by authorized Trust PACS administrators. AI platform cloud access is restricted to salted pseudonymous IDs. | **COMPLIANT** |
| **5. Everyone with access understands responsibilities** | All study personnel hold active Good Clinical Practice (GCP) and NHS Information Governance certifications. | **COMPLIANT** |
| **6. Comply with the law** | Fully compliant with UK Data Protection Act 2018, UK GDPR Articles 6(1)(e) and 9(2)(j), and the Common Law Duty of Confidentiality. | **COMPLIANT** |
| **7. The duty to share information for individual care** | An ethical escalation protocol is established to inform the Caldicott Guardian immediately if a critical missed finding is identified during post-hoc panel audit. | **COMPLIANT** |
| **8. Inform patients about how their information is used** | Transparent public notification provided via Trust website, emergency department fair processing notices, and national opt-out registry honored. | **COMPLIANT** |

---

## 3. Formal Declaration Request
The Caldicott Guardian is respectfully requested to approve the commencement of non-interventional silent DICOM mirroring under the terms of this memorandum.

---
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`

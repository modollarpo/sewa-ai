# DOC-09: Clinical Hazard Log & ISO 14971 Risk Matrix

**Document Identifier**: `SEWA-SAFE-HAZ-001`  
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.` (Transitioning to Prospective NHS Clinical Verification)  
**Security Classification**: `OFFICIAL-SENSITIVE / NHS CLINICAL GOVERNANCE & RESEARCH DOSSIER`  
**Governing Study**: `SEWA-SHADOW-1` (Multicenter Prospective Observational Shadow-Mode Clinical Validation)  
**Target Recipient / Authority**: Manufacturer CSO, Trust CSO, and Clinical Risk Management Committee  
**Sponsoring Entity**: SEWA AI Health Technologies / Storegrill Inc Ltd  
**Academic & Adoption Partners**: Health Innovation West Midlands (HIWM) & Participating NHS Foundation Trusts  
**Effective Date**: 2026-11-07  
**Version**: 2.0 (Institutional Master Release)

---

## 1. Risk Evaluation Methodology (DCB0129 / ISO 14971 Standard)

* **Severity**: 5: Catastrophic | 4: Major | 3: Moderate | 2: Minor | 1: Insignificant
* **Likelihood**: 5: Very Likely | 4: Likely | 3: Possible | 2: Unlikely | 1: Very Unlikely
* **Risk Bands**: Very High / High (Unacceptable) | Medium (Tolerable under ALARP) | Low / Very Low (Acceptable)

---

## 2. Formal Clinical Hazard Register

| Hazard ID | Hazard Description | Inherent Risk (Sev x Lik) | Architectural & Code Mitigations | Residual Risk (Sev x Lik) | Status |
| :--- | :--- | :---: | :--- | :---: | :---: |
| **HAZ-001** | False negative triage prioritization (acute ICH misclassified as normal) | 4 x 3 = 12<br>(High) | Conformal risk control threshold (lambda = 0.0298) guarantees FNR <= 5.0%. Mandatory Consultant Radiologist sign-off on 100% of scans. Zero autonomous unreviewed discharge. | 4 x 1 = 4<br>(Very Low) | **ALARP** |
| **HAZ-002** | Skull bone gradient artifact triggering false positive alert | 3 x 3 = 9<br>(Medium) | Anatomically Masked HiResCAM suppresses calvarial bone gradients using parenchymal HU threshold (0 to +85 HU). | 3 x 1 = 3<br>(Very Low) | **ALARP** |
| **HAZ-003** | Ingestion of corrupted, truncated, or low-slice CT acquisitions | 4 x 3 = 12<br>(High) | Strict Fail-Closed Policy: < 8 slices, missing headers, or out-of-range HU directly flags `requiresHumanReview: true`. Auto-clearing strictly blocked. | 4 x 1 = 4<br>(Very Low) | **ALARP** |
| **HAZ-004** | Unauthorized sign-off or unverified automated report dispatch | 4 x 3 = 12<br>(High) | Server-side RBAC, JWT validation, SQL CHECK constraints (`signedBy` and `signedAt` NOT NULL), and suppression of HL7/FHIR output until approved. 22 negative tests verify rejection. | 4 x 1 = 4<br>(Very Low) | **ALARP** |
| **HAZ-005** | Scanner domain drift causing prediction instability across sites | 3 x 3 = 9<br>(Medium) | Zero-label AdaBN realigns running batch normalization statistics to local scanner hardware distribution without modifying weights. | 3 x 1 = 3<br>(Very Low) | **ALARP** |

---
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`

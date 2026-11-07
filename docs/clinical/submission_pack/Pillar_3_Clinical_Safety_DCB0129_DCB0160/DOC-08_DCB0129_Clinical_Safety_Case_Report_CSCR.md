# DOC-08: DCB0129 Clinical Safety Case Report (CSCR)

**Document Identifier**: `SEWA-SAFE-DCB0129-001`  
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.` (Transitioning to Prospective NHS Clinical Verification)  
**Security Classification**: `OFFICIAL-SENSITIVE / NHS CLINICAL GOVERNANCE & RESEARCH DOSSIER`  
**Governing Study**: `SEWA-SHADOW-1` (Multicenter Prospective Observational Shadow-Mode Clinical Validation)  
**Target Recipient / Authority**: Trust Chief Clinical Information Officer (CCIO) and Clinical Safety Officers  
**Sponsoring Entity**: SEWA AI Health Technologies / Storegrill Inc Ltd  
**Academic & Adoption Partners**: Health Innovation West Midlands (HIWM) & Participating NHS Foundation Trusts  
**Effective Date**: 2026-11-07  
**Version**: 2.0 (Institutional Master Release)

---

## 1. Clinical Safety Officer (CSO) Declaration of Compliance

I hereby confirm that:
1. I am a licensed medical practitioner registered with the General Medical Council (GMC) with formal training in NHS Digital Clinical Risk Management (DCB0129 / DCB0160).
2. The clinical risks associated with the deployment of **SEWA XAI** under `SEWA-SHADOW-1` have been systematically identified, evaluated, and mitigated to As Low As Reasonably Practicable (ALARP).
3. Because the system operates in a **passive, parallel shadow mode** with zero clinical display during active patient care, the residual clinical risk to patients is assessed as **Broadly Acceptable**.

**Manufacturer Clinical Safety Officer**:  
Name: Dr. [Safety Lead Name], MBBS, MSc, MRCS  
GMC Reference: [GMC Number]  
Signature: `[APPROVED FOR SEWA-SHADOW-1 DEPLOYMENT]`  
Date: 2026-11-07

---

## 2. System Overview & Safety Architecture

* **Frozen Checkpoint**: `classifier_v2a1.pt` (CPU-optimized, sub-1.5s execution).
* **Conformal Calibration**: Statistically bounded False Negative Rate (target FNR <= 5.0%) calibrated at lambda = 0.0298, verified at 3.70% test FNR on CQ500 external holdout.
* **Skull Gradient Suppression**: Anatomically Masked HiResCAM removes calvarial bone gradient artifacts (0 to +85 HU).
* **Consultant Radiologist Sign-Off Gating**: 100% of scans require authenticated consultant radiologist review. Downstream HL7/FHIR transmission is strictly blocked until sign-off.

---
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`

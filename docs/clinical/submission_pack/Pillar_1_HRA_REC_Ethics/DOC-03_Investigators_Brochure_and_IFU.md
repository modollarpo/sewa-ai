# DOC-03: Medical Device Investigator's Brochure (IB) & Instructions for Use

**Document Identifier**: `SEWA-CLIN-IB-001`  
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.` (Transitioning to Prospective NHS Clinical Verification)  
**Security Classification**: `OFFICIAL-SENSITIVE / NHS CLINICAL GOVERNANCE & RESEARCH DOSSIER`  
**Governing Study**: `SEWA-SHADOW-1` (Multicenter Prospective Observational Shadow-Mode Clinical Validation)  
**Target Recipient / Authority**: Clinical Investigators, Radiologists, and Trust Research Governance Offices  
**Sponsoring Entity**: SEWA AI Health Technologies / Storegrill Inc Ltd  
**Academic & Adoption Partners**: Health Innovation West Midlands (HIWM) & Participating NHS Foundation Trusts  
**Effective Date**: 2026-11-07  
**Version**: 2.0 (Institutional Master Release)

---

## 1. Device Description & Technical Summary

**Device Name**: SEWA XAI Multimodal Clinical Triage Platform  
**Software Version**: Release 2.4.1 (Frozen Model Checkpoint: `classifier_v2a1.pt`)  
**Intended Purpose**: Automated emergency head CT triage, out-of-distribution anomaly detection, and explainable priority routing.  
**Classification**: Investigational Medical Device Software (Pre-market TRL 5 transitioning to TRL 6 under prospective study `SEWA-SHADOW-1`).

---

## 2. Technical Architecture & Pre-Clinical Verification

### 2.1 Neural Network Backbone
* EfficientNet-B0 architecture taking 3-channel composite head CT windows:
  - Channel 0: Brain Window (WL +40 HU, WW 80 HU)
  - Channel 1: Blood/Subdural Window (WL +75 HU, WW 130 HU)
  - Channel 2: Bone Window (WL +600 HU, WW 2000 HU)
* Penultimate 1280-dimensional feature extraction.

### 2.2 Risk Control & Adaptation Mechanisms
1. **Split Conformal Risk Control**: Statistically bounded False Negative Rate calibrated at lambda = 0.0298 (targeting FNR <= 5.0%). Observed holdout test FNR: 3.70% (96.3% sensitivity) across 162 positive ICH cases in the CQ500 external validation cohort.
2. **Zero-Label AdaBN**: Adapts running normalisation statistics to local scanner variation without altering discriminative feature weights.
3. **Anatomically Masked HiResCAM**: High-resolution attribution maps masked by 0 to +85 HU parenchymal windows to eliminate calvarial bone gradient artifacts.

---

## 3. Operating Instructions (Shadow-Mode Validation)

1. The software executes autonomously via mirrored DICOM C-STORE on **Port 2762 (DICOM-TLS BCP 195)**.
2. Study outputs are written exclusively to an immutable research audit database.
3. Attending radiologists perform standard clinical care without AI visualization.
4. Post-hoc panel readers access the de-identified review interface for gold-standard arbitration.

---
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`

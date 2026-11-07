# DOC-IP-02: Joint Intellectual Property & Commercialisation Charter

**Document Identifier**: `SEWA-PART-IP-002`  
**Partner Pack Category**: `Academic University Partners & Co-Sponsors`  
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.` (Transitioning to Prospective NHS Clinical Verification)  
**Security Classification**: `OFFICIAL-SENSITIVE / RESEARCH & COMMERCIAL PARTNERSHIP DOSSIER`  
**Governing Study Protocol**: `SEWA-SHADOW-1` (Multicenter Prospective Observational Shadow-Mode Clinical Validation)  
**Target Recipient / Authority**: Academic Technology Transfer Offices, University IP Committees & Legal Counsels  
**Commercial Sponsor**: SEWA AI Health Technologies / Storegrill Inc Ltd  
**Academic & Adoption Partners**: Participating University Medical Schools, Health Innovation West Midlands (HIWM), NIHR HealthTech Research Centres  
**Effective Date**: 2026-11-07  
**Version**: 2.0 (Institutional Master Release)

---

## 1. Context & Purpose

In medical artificial intelligence translational research, a precise demarcation between **commercial background proprietary technology** and **scholarly academic foreground discoveries** is essential to protect private venture capital investment while safeguarding academic freedom and open-science integrity.

This Charter establishes the binding Intellectual Property (IP) allocation framework for all work conducted under the `SEWA-SHADOW-1` clinical validation study.

---

## 2. Background Intellectual Property (Background IP)

All intellectual property, proprietary software, mathematical algorithms, trade secrets, know-how, and patents generated, filed, or owned by either party prior to the effective date of this collaboration, or generated entirely outside the scope of the study, shall remain the sole and exclusive property of the originating party.

### 2.1 SEWA AI Background IP Schedule
The Academic Partner explicitly acknowledges that the following assets constitute the proprietary Background IP of Storegrill Inc Ltd / SEWA AI:
1. **Core Convolutional & Vision Backbone**: Deep neural network architectures, pre-trained feature extractors, and learned model weights (`classifier_v2a1.pt`).
2. **Zero-Label Adaptive Batch Normalisation (AdaBN)**: Test-time domain adaptation algorithms realigning normalization statistics across scanner vendors without label supervision.
3. **Relative Mahalanobis Distance (RMD) OOD Engine**: Out-of-distribution detection algorithms measuring manifold shifts against class-conditional Gaussian background distributions.
4. **Anatomically-Masked HiResCAM**: High-resolution class activation mapping without global pooling, incorporating Hounsfield Unit bone-suppression masking (0 to +85 HU).
5. **Nine-Layer Metacognition Safety Architecture**: Multi-gate safety gating combining conformal risk control, epistemic uncertainty variance, and physiological plausibility checks.
6. **Patent Applications & Filings**:
   - Master Specification: *“Autonomous Medical Diagnostic Triage System and Failure-Mitigation Metacognitive Safety Engine for Emergency Neurological Computed Tomography”* (UK Patent Application No. 2, Priority Filings & Drawings).

### 2.2 University Background IP Schedule
The Industry Sponsor explicitly acknowledges that the following assets constitute the Background IP of the University:
1. Historical clinical databases, teaching file archives, and departmental registries.
2. Pre-existing proprietary academic statistical evaluation scripts and biostatistical models.
3. University trademarks, academic crests, and institutional brand collateral.

---

## 3. Foreground Intellectual Property (Foreground IP)

Foreground IP encompasses all inventions, discoveries, data, insights, software modifications, and publications generated directly in the execution of the `SEWA-SHADOW-1` study.

| Asset Class | Definition | Ownership Allocation | Commercial Exploitation Rights |
| :--- | :--- | :---: | :---: |
| **Clinical Trial Raw Data** | De-identified clinical DICOM scans, metadata, and site operational logs. | **Trust / Joint Custody** (NHS Governance) | Non-commercial research & regulatory audit only. |
| **Ground Truth Annotations** | 3-Reader expert neuroradiologist volumetric bounding boxes and consensus labels. | **Jointly Owned** | University retains non-exclusive academic research licence; SEWA AI receives perpetual royalty-free licence for model retraining. |
| **Statistical & Clinical Findings** | Performance metrics (Sensitivity, Specificity, NPV, PPV, Likelihood Ratios). | **Public Domain** (via publication) | Open publication under CC-BY licence. |
| **Software Improvements & Inventions** | Algorithmic code optimizations, architecture updates, or feature enhancements. | **SEWA AI** | 100% owned by SEWA AI. |
| **Scholarly Publications** | Journal manuscripts, conference abstracts, academic presentations. | **Academic Authors** | Universal academic copyright / Green Open Access. |

---

## 4. Academic Publication & Open Access Strategy

1. **Commitment to Open Science**: Both parties commit to publishing study outcomes in high-impact open-access medical journals (e.g., *The Lancet Digital Health*, *Radiology*, *BMJ Health & Care Informatics*) under Creative Commons Attribution (CC-BY 4.0) licences.
2. **Data Availability Statement**: In accordance with NHS Health Research Authority (HRA) data sharing guidelines, anonymised summary statistical matrices, confusion tables, and calibration curves shall be deposited in an open academic repository (e.g., Zenodo / Figshare) upon publication of the primary manuscript.
3. **Public Data Disclaimer**: Every academic output, abstract, poster, and paper shall prominently feature the regulatory declaration:
   > *"FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE. Pre-market prospective observational shadow-mode research conducted under UK MDR 2002 (as amended). SEWA AI is an investigational device."*

---

## 5. Commercial Licensing & Academic Research Exemption

1. **Academic Research Exemption**: SEWA AI grants the Academic Partner a non-exclusive, non-transferable, royalty-free, perpetual licence to use study-derived validation datasets and anonymised ground truth annotations solely for internal non-commercial research, education, and post-graduate teaching.
2. **Commercial Exploitation**: The Academic Partner grants SEWA AI an irrevocable, world-wide, perpetual, royalty-free licence to incorporate study validation results, reader arbitration insights, and derived performance matrices into its regulatory technical files (UKCA/CE), FDA 510(k) submissions, and commercial product marketing documentation.

---

## 6. Execution Sign-Off

```
For Storegrill Inc Ltd / SEWA AI:            For Academic Partner University:
Name: Dr. [Commercial Lead Name]             Name: Prof. [Dean of Research Name]
Title: Chief Executive Officer               Title: Pro-Vice-Chancellor (Research)
Date: 2026-11-07                             Date: [Pending Institutional Review]
```

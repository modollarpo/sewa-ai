# DOC-ESF-03: NICE Evidence Standards Framework (ESF) Tier C Gap Analysis

**Document Identifier**: `SEWA-PART-ESF-003`  
**Partner Pack Category**: `Health Innovation West Midlands (HIWM) & AHSN Network`  
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.` (Transitioning to Prospective NHS Clinical Verification)  
**Security Classification**: `OFFICIAL-SENSITIVE / RESEARCH & COMMERCIAL PARTNERSHIP DOSSIER`  
**Governing Study Protocol**: `SEWA-SHADOW-1` (Multicenter Prospective Observational Shadow-Mode Clinical Validation)  
**Target Recipient / Authority**: NICE Evaluation Committees, HIWM Evidence Leads & NHS Clinical Evaluators  
**Commercial Sponsor**: SEWA AI Health Technologies / Storegrill Inc Ltd  
**Academic & Adoption Partners**: Participating University Medical Schools, Health Innovation West Midlands (HIWM), NIHR HealthTech Research Centres  
**Effective Date**: 2026-11-07  
**Version**: 2.0 (Institutional Master Release)

---

## 1. Regulatory Context: NICE ESF for Digital Health Technologies

The **NICE Evidence Standards Framework (ESF) for Digital Health Technologies (DHTs)** categorizes technologies based on functional risk and clinical impact.

Because SEWA AI autonomously analyzes diagnostic neuro-imaging data to guide prioritization, worklist sorting, and clinical triage of acute intracranial haemorrhage, it is classified as a **Tier C Digital Health Technology** (*Interventions that provide active clinical decision support or triage influencing clinical care*).

---

## 2. NICE ESF Tier C Compliance Matrix

| ESF Evidence Standard | NICE Requirement Description | Current SEWA Status (TRL 5) | `SEWA-SHADOW-1` Target (TRL 6) | Gap Closure Action |
| :--- | :--- | :---: | :---: | :--- |
| **Standard 1: Credibility with UK Health Professionals** | Endorsed by practicing clinicians; clear clinical logic and biologically plausible mechanisms. | **PARTIAL** (Neuroradiologist input on design) | **COMPLIANT** (3-reader expert clinical study co-authorship) | Formal clinical review panel under Chief Investigator. |
| **Standard 2: Relevant Target Population** | Tested on representative NHS target population matching intended use. | **PARTIAL** (Evaluated on CQ500 public multi-scanner cohort) | **COMPLIANT** (1,200 consecutive unselected NHS emergency scans) | Real-world unselected NHS cohort in shadow mode. |
| **Standard 3: Analytical Validity** | Accuracy, precision, robustness, and reproducibility of the algorithm. | **COMPLIANT** (Retrospective sensitivity 96.3%, AUROC 0.963) | **VERIFIED** (Prospective statistical verification by independent biostatistician) | Pre-registered Statistical Analysis Plan (DOC-SAP-03). |
| **Standard 4: Clinical Validity** | Prospective demonstration that system achieves clinically acceptable performance. | **PLANNED** (Addressed by `SEWA-SHADOW-1`) | **COMPLIANT** (Demonstrated $\ge 95\%$ sensitivity in live clinical shadow stream) | Execution of shadow validation protocol (DOC-01). |
| **Standard 5: Ongoing Performance Monitoring** | Post-deployment surveillance, drift detection, and algorithmic audits. | **COMPLIANT** (RMD OOD detector + AdaBN domain tracking) | **OPERATIONAL** (Automated drift monitoring on daily DICOM intake) | Production telemetry and continuous drift logs. |
| **Standard 6: Equality and Health Disparities** | Analysis of algorithmic fairness across diverse ethnic and demographic groups. | **PARTIAL** (Multi-centre public dataset testing) | **COMPLIANT** (NHS CORE20PLUS5 disparity analysis) | Formal sub-group audit under DOC-PPIE-03. |
| **Standard 7: Economic Demonstration** | Transparent health economic model showing budget impact and efficiency gains. | **COMPLIANT** (Comprehensive Budget Impact Model completed) | **VALIDATED** (Live measurement of time-to-notification savings) | Health economic report co-authored with HIWM (DOC-BIM-02). |

# DOC-01: IRAS Full Clinical Study Protocol Master Specification

**Document Identifier**: `SEWA-CLIN-PROT-001`  
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.` (Transitioning to Prospective NHS Clinical Verification)  
**Security Classification**: `OFFICIAL-SENSITIVE / NHS CLINICAL GOVERNANCE & RESEARCH DOSSIER`  
**Governing Study**: `SEWA-SHADOW-1` (Multicenter Prospective Observational Shadow-Mode Clinical Validation)  
**Target Recipient / Authority**: NHS Health Research Authority (HRA), Research Ethics Committees (REC), and Trust R&D Offices  
**Sponsoring Entity**: SEWA AI Health Technologies / Storegrill Inc Ltd  
**Academic & Adoption Partners**: Health Innovation West Midlands (HIWM) & Participating NHS Foundation Trusts  
**Effective Date**: 2026-11-07  
**Version**: 2.0 (Institutional Master Release)

---

## 1. Protocol Sign-Off & Investigator Declaration

By signing below, the undersigned confirm that they have read, understood, and agreed to conduct the study in accordance with this protocol, the Declaration of Helsinki, ICH Good Clinical Practice (E6 R2), UK Data Protection Act 2018 / UK GDPR, and applicable NHS Digital Clinical Safety Standards (DCB0129 / DCB0160).

| Role | Name, Credentials & Title | Institution / Department | Professional Registration | Signature / Status | Date |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **Chief Investigator (CI)** | Dr. [Lead Clinician Name], MBChB, FRCR<br>Consultant Neuroradiologist | Department of Clinical Radiology,<br>Participating NHS Foundation Trust | GMC No. [Pending Trust Review] | `[PENDING SITE APPOINTMENT]` | — |
| **Manufacturer Clinical Safety Officer** | Dr. [Safety Lead Name], MBBS, MSc<br>Clinical Safety Officer (CSO) | SEWA AI Regulatory Affairs &<br>Clinical Governance | GMC No. [Manufacturer CSO] | `[APPROVED v2.0]` | 2026-11-07 |
| **Lead AI Architect** | Dr. [Technical Lead Name], PhD<br>Chief AI Scientist | SEWA AI Research & Development | Chartered Engineer (CEng) | `[VERIFIED v2.0]` | 2026-11-07 |
| **Trust Clinical Safety Officer** | Dr. [Trust CCIO Name], MBChB, FRCR<br>Chief Clinical Information Officer | Participating NHS Foundation Trust | GMC No. [Trust Review] | `[PENDING TRUST REVIEW]` | — |
| **Academic Innovation Lead** | Senior Innovation Advisor / Lead | Health Innovation West Midlands (HIWM) | NHS AHSN Network | `[PENDING TRUST REVIEW]` | — |

---

## 2. Study Rationale & Clinical Background

### 2.1 The NHS Emergency Diagnostic Bottleneck
Diagnostic imaging services across NHS England face an unprecedented operational crisis:
1. **Demand Expansion**: Over 2.5 million emergency head CT examinations are performed annually (NHS Digital Diagnostic Imaging Dataset - DID), expanding at 7%–9% year-on-year.
2. **Workforce Shortfall**: The Royal College of Radiologists (RCR) 2023 Census identifies a 29% UK consultant radiologist shortfall (projected to reach 39% by 2030). In acute West Midlands trusts, emergency radiologist vacancy rates average 26%.
3. **Queue Latency**: Routine out-of-hours head CT queues delay acute intracranial haemorrhage (ICH) review by 120 to 240+ minutes, frequently breaching the NICE 60-minute imaging target for acute stroke and traumatic brain injury.
4. **Financial Burden**: Annual locum and outsourced teleradiology expenditures exceed £285 million in England, while acute neurological bed-days cost £450–£600 per day.

### 2.2 Investigational Solution: SEWA XAI Shadow-Mode
SEWA XAI provides an automated, sub-1.5 second CPU-executable clinical triage and safety platform. Prior to interventional clinical deployment, algorithm safety must be established without exposing patients to investigational diagnostic risk. 

**SEWA-SHADOW-1** deploys an isolated, non-interfering **shadow-mode architecture**:
- Mirrored DICOM C-STORE network ingestion directly from hospital PACS.
- Real-time zero-label scanner domain adaptation (AdaBN, ADR 004).
- Statistically guaranteed False Negative Rate (target FNR <= 5.0%) using Split Conformal Risk Control calibrated at lambda = 0.0298.
- **Zero display** of AI predictions to clinicians during active patient care.
- Post-hoc arbitration by a 3-consultant expert neuroradiology panel to establish clinical ground truth.

---

## 3. Study Objectives & Primary/Secondary Endpoints

### 3.1 Primary Confirmatory Endpoints
1. **Primary Safety Endpoint**: Conditional False Negative Rate (FNR) on acute ICH at lambda = 0.0298: Target FNR <= 5.0% (Sensitivity >= 95.0%).
2. **Primary Efficiency Endpoint**: Time-to-Notification for Critical Findings: <= 10 minutes from scan completion to triage queue prioritization.
3. **Autonomous Normal Triage Prioritization**: Safe prioritization routing of >= 10.0% true-normal scans to routine reading queues (with empirical FNR <= 5.0%), maintaining mandatory consultant radiologist review and sign-off on 100% of cases.

### 3.2 Secondary Exploratory Endpoints
1. **Subtype Diagnostic Recall**: Reported separately across individual ICH subtypes (IPH, SDH, EDH, IVH, SAH); SAH target >= 88.0%.
2. **Secondary Gate Interception**: Proportion of classifier false negatives flagged by secondary OOD (RMD > 52.05) or Epistemic gates (MC-Dropout variance > 3.50e-4).
3. **Technical Pipeline Reliability**: Complete pipeline execution rate >= 99.5%; 100% fail-closed on corrupt or truncated DICOM stacks.

---

## 4. Cohort Selection & Statistical Power

### 4.1 Eligibility Criteria
* **Inclusion Criteria**:
  1. Patients aged >= 18 years undergoing emergency non-contrast axial head CT at participating acute centers.
  2. Complete volumetric series with slice thickness <= 5.0 mm.
  3. Successfully reconstructed DICOM pixel arrays covering the intracranial vault.
* **Exclusion Criteria**:
  1. Contrast-enhanced CT or CT angiography series.
  2. Severe motion degradation rendering the scan clinically uninterpretable by the attending radiologist.
  3. Truncated acquisitions (< 8 valid brain slices).
  4. Active registration in the NHS National Data Opt-Out repository.

### 4.2 Sample Size & Statistical Power
* **Hypothesis Testing**: H0: FNR > 0.05 versus H1: FNR <= 0.05.
* **Power Calculation**: Based on exact binomial non-inferiority testing at alpha = 0.05 with 80% statistical power, a minimum of **250 confirmed positive ICH examinations** are required across participating centers.
* Assuming a baseline acute ICH prevalence of 15% among emergency department head CTs, the target enrollment is **N = 1,667 consecutive scans** (yielding >= 1,500 complete evaluable examinations).

---

## 5. Independent Neuroradiology Panel Arbitration

Clinical ground truth is established via structured post-hoc independent review:
1. **Attending Report**: The original NHS Trust clinical report is extracted from the Radiology Information System (RIS).
2. **Independent Double Reading**: Two independent Consultant Neuroradiologists, blinded to each other and to SEWA AI outputs, review the de-identified scan.
3. **Discrepancy Arbitration**: If discordance occurs between the two readers or against the original clinical report, an Arbitration Panel of 3 Senior Consultant Neuroradiologists reviews the scan alongside clinical history and follow-up imaging to establish the definitive gold standard.

---
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`

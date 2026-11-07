#!/usr/bin/env python3
"""
SEWA AI — Comprehensive SPIRIT-AI Clinical Study Protocol Generator
Generates the exhaustive, institutional-grade 20-section Master Clinical Study Protocol
for SEWA-SHADOW-1 (DOC-01), adhering to SPIRIT-AI, CONSORT-AI, ICH-GCP E6 (R2),
UK Policy Framework for Health and Social Care Research, DCB0129/DCB0160, and NICE ESF Tier C.

Compiles Markdown, Word (.docx), and ReportLab PDF (.pdf) formats with SEWA branding.

MARKING: FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.
"""

import os
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))
from build_clinical_validation_dossier import build_docx, build_pdf

BASE_DIR = Path(r"c:\sewa_extract")
LOGO_PATH = BASE_DIR / "docs" / "assets" / "logo-horizontal-light.png"

P1_DIR = BASE_DIR / "docs" / "clinical" / "submission_pack" / "Pillar_1_HRA_REC_Ethics"
NIHR_DIR = BASE_DIR / "docs" / "clinical" / "submission_pack" / "Partner_Pack_NIHR_RRDN"
MASTER_MD = BASE_DIR / "docs" / "clinical" / "SEWA_SHADOW_1_Clinical_Study_Protocol_Master.md"

PROTOCOL_TEXT = r"""# Clinical Study Protocol Master Specification: SEWA-SHADOW-1

**Full Protocol Title**: Multicentre Prospective Observational Shadow-Mode Clinical Validation of an Autonomous Artificial Intelligence System with Multi-Gate Metacognitive Safety Architecture for Emergency Non-Contrast Head CT Triage in Suspected Intracranial Haemorrhage  
**Short Title / Acronym**: **SEWA-SHADOW-1**  
**Protocol Identifier**: `SEWA-CLIN-PROT-001`  
**Protocol Version**: Version 2.0 (Institutional Master Release)  
**Effective Date**: 2026-11-07  
**Study Phase**: Pre-Market Prospective Observational Clinical Validation (TRL 6 / Non-Significant Risk / Non-Interventional)  
**Statutory Regulatory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.` (Transitioning to Prospective NHS Clinical Verification)  
**Security Classification**: `OFFICIAL-SENSITIVE / NHS CLINICAL RESEARCH & GOVERNANCE DOSSIER`  
**Sponsoring Legal Entity**: Storegrill Inc Ltd (trading as SEWA AI Health Technologies)  
**Academic & Adoption Partners**: Health Innovation West Midlands (HIWM), NIHR HealthTech Research Centres, Participating University Medical Schools & NHS Foundation Trusts  
**Target Submission Body**: NHS Health Research Authority (HRA), Research Ethics Committees (REC), and Trust Research & Development (R&D) Offices via IRAS  

---

## 1. Protocol Sign-Off & Institutional Endorsement

By signing below, the Chief Investigator, Sponsor Representatives, and Clinical Safety Officers confirm that they have read, agreed to, and will conduct this study in full conformity with:
1. The **World Medical Association Declaration of Helsinki** (Ethical Principles for Medical Research Involving Human Subjects).
2. The **International Council for Harmonisation (ICH) Good Clinical Practice (GCP E6 R2)** standards.
3. The **UK Policy Framework for Health and Social Care Research** (HRA).
4. The **UK Data Protection Act 2018 / UK GDPR** and Caldicott Principles.
5. NHS Digital Clinical Safety Standards **DCB0129** (Manufacturer) and **DCB0160** (Health Organisation).

| Institutional Role | Name, Degrees & Professional Title | Institution / Department | Professional Registration | Signature / Status | Date |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **Chief Investigator (CI)** | Dr. [Lead Clinician Name], MBChB, FRCR<br>Consultant Neuroradiologist | Department of Clinical Radiology,<br>Participating NHS Foundation Trust | GMC No. [Pending Trust Review] | `[PENDING SITE APPOINTMENT]` | — |
| **Academic Co-Sponsor Lead** | Prof. [Dean of Research Name], MD, FRCP<br>Chair of Neuroimaging & Dean | Faculty of Medicine & Health Sciences,<br>Participating University Partner | GMC No. [University Sponsor] | `[PENDING INSTITUTIONAL REVIEW]` | — |
| **Manufacturer Clinical Safety Officer** | Dr. [Safety Lead Name], MBBS, MSc<br>Clinical Safety Officer (CSO) | SEWA AI Regulatory Affairs &<br>Clinical Safety Directorate | GMC No. [Manufacturer CSO] | `[APPROVED v2.0]` | 2026-11-07 |
| **Lead AI Architect & Chief Scientist** | Dr. [Technical Lead Name], PhD<br>Chief AI Scientist | SEWA AI Research & Development | Chartered Engineer (CEng) | `[VERIFIED v2.0]` | 2026-11-07 |
| **Trust Clinical Safety Officer** | Dr. [Trust CCIO Name], MBChB, FRCR<br>Chief Clinical Information Officer | Participating NHS Foundation Trust | GMC No. [Trust Review] | `[PENDING TRUST REVIEW]` | — |
| **Academic Innovation Advisor** | Senior Innovation Advisor / Lead | Health Innovation West Midlands (HIWM) | NHS AHSN Network | `[ENDORSED v2.0]` | 2026-11-07 |

---

## 2. Executive Summary & Plain English Synopsis

### 2.1 Plain English Summary
When patients present to an NHS Emergency Department with head trauma or symptoms of a stroke, an urgent non-contrast head CT scan is performed. Radiologists must review these scans immediately to detect acute bleeding inside the skull (Intracranial Haemorrhage - ICH). Because bleeding is life-threatening, emergency neurosurgical intervention or blood-pressure reversal must begin as rapidly as possible. However, due to severe national shortages of radiologists, scans often wait in unsorted hospital worklists for 45 to 180 minutes, especially at night and on weekends.

SEWA AI is an emergency medical software platform designed to examine non-contrast head CT scans in under 2 seconds. It automatically flags scans showing acute bleeding so that radiologists can review the most critical emergencies first. 

**SEWA-SHADOW-1** is a prospective observational clinical study evaluating this technology across $N = 1,200$ consecutive emergency head CTs in participating NHS hospitals. The software will operate in a strictly **silent "shadow mode"**: it will receive a copy of each scan over a secure hospital network connection, calculate its triage score, and record its findings in a secured research database. **The AI's findings will NOT be shown to treating emergency doctors or radiologists during active patient care.** Every patient will receive standard NHS radiological care, and every scan will be fully reported by consultant radiologists as normal. After standard clinical reporting is finished, independent expert neuroradiologists will compare the AI's triage accuracy against the official hospital reports. This study introduces **zero risk to patients, zero delay to care, and zero change to normal NHS clinical workflows**.

### 2.2 Study Summary Table
* **Study Type**: Prospective, multicentre, non-interventional, observational shadow-mode clinical validation.
* **Target Cohort**: $N = 1,200$ consecutive unselected adult emergency non-contrast head CTs.
* **Primary Objective**: Confirm that the autonomous triage engine achieves $\ge 95.0\%$ diagnostic sensitivity for acute Intracranial Haemorrhage (False Negative Rate $\le 5.0\%$) at the pre-registered split-conformal risk threshold $\lambda = 0.0298$.
* **Secondary Objectives**: Evaluate subtype recall across 5 anatomical compartments (IPH, SAH, SDH, EDH, IVH), measure secondary safety gate interception (Relative Mahalanobis OOD distance and Monte Carlo Dropout epistemic variance), and evaluate virtual time-to-notification savings.
* **Duration**: 6 months live enrollment + 2 months independent panel arbitration and statistical reporting.
* **Clinical Setting**: NHS Acute Foundation Trust Emergency Departments, Hyperacute Stroke Units (HASUs), and Major Trauma Centres.

---

## 3. Clinical Background, Unmet Need & Scientific Rationale

### 3.1 The NHS Emergency Diagnostic Bottleneck
Diagnostic imaging services across NHS England operate under unprecedented demand pressures:
1. **Demand Expansion**: Over 2.5 million emergency head CT examinations are performed annually (NHS Digital Diagnostic Imaging Dataset), expanding by 7%–9% year-on-year due to aging demographics, anticoagulant use, and updated NICE Head Injury (NG232) guidance.
2. **Workforce Shortages**: The Royal College of Radiologists (RCR) 2023 Census identifies a **29% national consultant radiologist deficit**, projected to reach 39% by 2030. In acute trusts across the West Midlands and North East, emergency out-of-hours radiologist vacancy rates exceed 26%.
3. **Queue Latency**: Unsorted first-in, first-out (FIFO) worklists frequently produce out-of-hours reporting turnaround delays of **45 to 180+ minutes**, breaching the NICE 60-minute imaging target for acute stroke and traumatic brain injury.
4. **Clinical Consequences ("Time is Brain")**: In acute stroke, an estimated **1.9 million neurons die every minute** that treatment is delayed. For acute intracranial bleeds, delay in neurosurgical evacuation or intensive blood-pressure lowering directly increases haematoma expansion, morbidity, and mortality.
5. **Financial Burden**: NHS trusts in England spend over £285 million annually on commercial out-of-hours teleradiology locum outsourcing.

### 3.2 The Pre-Clinical Evidence Base (TRL 5 Feasibility)
The core algorithmic components of SEWA AI have been developed and evaluated on large multi-centre public benchmarking datasets (CQ500, RSNA Head CT):
* **Diagnostic Sensitivity**: Demonstrated 96.3% sensitivity (156/162 positive studies detected) and AUROC of 0.963 on external holdout testing at operational threshold $\lambda = 0.0298$.
* **Subtype Sensitivity**: 97.4% intraparenchymal (IPH), 88.1% subarachnoid (SAH), 94.6% subdural (SDH), and 100.0% extradural (EDH).
* **Multi-Scanner Domain Adaptation**: Test-time Zero-Label Adaptive Batch Normalisation (AdaBN) successfully normalized domain shift across GE, Siemens, Philips, and Canon scanners without hospital-specific retraining.
* **Safety Gating & Out-of-Distribution Detection**: Secondary Relative Mahalanobis Distance (RMD) and Monte Carlo Dropout epistemic variance gates intercepted complex, atypical, and artifact-corrupted scans.

### 3.3 The Scientific Imperative for Shadow-Mode Validation (TRL 6)
Public benchmarking evaluations, while statistically rigorous, do not capture real-world clinical hospital heterogeneity:
* Retrospective datasets often exclude truncated or motion-degraded scans that occur in chaotic emergency resuscitations.
* Hospital PACS networks introduce varied transfer syntaxes, slice reconstruction intervals (0.625mm to 5mm), and scanner calibration drifts.
* Direct interventional deployment of an unvalidated AI in emergency clinical decision-making poses severe clinical safety risks (DCB0129 Hazard HAZ-001: missed haemorrhage causing treatment delay).

Therefore, conducting a **prospective observational shadow-mode validation study** in an active NHS clinical environment is scientifically mandatory to bridge the gap between pre-clinical feasibility (TRL 5) and regulatory conformity / active clinical piloting (TRL 6/7).

---

## 4. SPIRIT-AI Protocol Checklist & Alignment Matrix

This protocol is structured in formal compliance with the **SPIRIT-AI (Standard Protocol Items: Recommendations for Interventional Trials — Artificial Intelligence Extension)** guidelines:

| SPIRIT-AI Item | Protocol Specification & Implementation in SEWA-SHADOW-1 | Protocol Section |
| :--- | :--- | :---: |
| **Item 1a / 1b: Title & Abstract** | Identifies the AI intervention, target condition (acute ICH), prospective shadow-mode design, and multi-gate safety architecture. | Title & Section 2 |
| **Item 2b: Background & Rationale** | Detailed clinical problem statement, RCR radiologist deficit, and explanation of why shadow-mode evaluation is required before active triage. | Section 3 |
| **Item 3a: Target Population** | Adult emergency department and acute trauma patients undergoing unselected non-contrast head CT. | Section 7 |
| **Item 4a: Eligibility Criteria** | Precise inclusion (slice thickness $\le 5$mm, complete vault) and exclusion criteria (contrast CT, severe unreadable motion, opt-out). | Section 7.2 |
| **Item 5a: Algorithm Versioning** | Model checkpoint frozen: `classifier_v2a1.pt` (EfficientNet-B0 INT8, 3-window input, locked conformal $\lambda = 0.0298$). | Section 10 |
| **Item 6a: Human-AI Interaction** | Pure shadow mode: AI inferences logged to sovereign audit database; zero display to treating clinicians; zero active workflow interaction. | Section 6 |
| **Item 7a: Out-of-Distribution Handling** | Relative Mahalanobis Distance (RMD $\tau = 52.05$) and MC-Dropout epistemic variance ($\tau = 3.50\times 10^{-4}$) flag corrupt or OOD scans. | Section 10.3 |
| **Item 8a: Reference Standard** | Three-reader blinded independent consultant neuroradiologist panel with majority arbitration and 30-day EHR verification. | Section 9 |

---

## 5. Study Objectives, Hypotheses & Endpoints

### 5.1 Primary Confirmatory Endpoints
1. **Primary Clinical Sensitivity (Safety Gate)**:
   * **Definition**: Proportion of true positive acute Intracranial Haemorrhage (ICH) examinations identified by SEWA AI as positive at the pre-registered split-conformal threshold $\lambda = 0.0298$.
   * **Target Benchmark**: Sensitivity $\ge 95.0\%$ (Conditional False Negative Rate $\text{FNR} \le 5.0\%$) with lower 95% Clopper-Pearson confidence interval bound exceeding $90.0\%$.
   * **Statistical Hypotheses**:  
     $H_0: \text{Sensitivity} \le 0.90 \quad \text{versus} \quad H_1: \text{Sensitivity} > 0.90$
2. **Primary Efficiency Endpoint (Virtual Time-to-Notification)**:
   * **Definition**: Virtual time delta between automated AI push notification timestamp ($T_{\text{AI}}$) and attending NHS consultant radiologist clinical report verification timestamp ($T_{\text{RIS}}$).
   * **Target Benchmark**: Median virtual alert generation $\le 120$ seconds from PACS DICOM C-STORE receipt, generating an estimated median reporting time acceleration of $\ge 45$ minutes out-of-hours.

### 5.2 Secondary Endpoints
1. **ICH Subtype Diagnostic Sensitivity**: Recall evaluated across the 5 anatomical haemorrhage compartments:
   * Intraparenchymal Haemorrhage (IPH) — Target $\ge 95.0\%$
   * Subarachnoid Haemorrhage (SAH) — Target $\ge 88.0\%$
   * Subdural Haematoma (SDH) — Target $\ge 92.0\%$
   * Extradural / Epidural Haematoma (EDH) — Target $\ge 95.0\%$
   * Intraventricular Haemorrhage (IVH) — Target $\ge 92.0\%$
2. **Diagnostic Accuracy Matrix**:
   * Specificity among unremarkable/normal head CTs (Target $\ge 80.0\%$).
   * Negative Predictive Value (NPV, Target $\ge 99.0\%$).
   * Positive Predictive Value (PPV) and Likelihood Ratios ($LR^+ > 4.5, LR^- < 0.05$).
   * Area Under the Receiver Operating Characteristic Curve (AUROC, Target $\ge 0.950$).
3. **Secondary Safety Gate Interception Rate**:
   * Quantitative audit measuring what proportion of any classifier false negatives are successfully escalated by the Relative Mahalanobis OOD gate ($RMD > 52.05$) or Epistemic Uncertainty gate ($\sigma^2_{\text{epi}} > 3.50\times 10^{-4}$).
4. **Autonomous Normal Triage Potential**:
   * Proportion of true-negative scans safely prioritized for routine reading queues without compromising patient safety, maintaining mandatory 100% consultant radiologist sign-off.
5. **Technical Pipeline Reliability & Fail-Closed Robustness**:
   * Pipeline completion rate $\ge 99.5\%$; 100% fail-closed execution on truncated, corrupt, or non-compliant DICOM series.

### 5.3 Exploratory Endpoints (CORE20PLUS5 Health Inequalities)
* Sub-group sensitivity and False Negative Rate parity across:
  * **Age**: $< 65$ years, $65–80$ years, $> 80$ years (evaluating senile brain atrophy effects).
  * **Sex**: Male versus Female cohorts.
  * **Deprivation**: Index of Multiple Deprivation (IMD) Quintiles 1 to 5.
  * **Ethnicity**: White, South Asian, Black, and Mixed demographic cohorts in the West Midlands / North East.
* Scanner Vendor Robustness: Sensitivity stability across GE, Siemens, Philips, and Canon acquisition hardware.

---

## 6. Study Design & Blinded Shadow-Mode Architecture

### 6.1 Study Architecture Diagram

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                              NHS TRUST CLINICAL NETWORK                                │
│                                                                                        │
│   [Emergency CT Scanners] (GE / Siemens / Philips / Canon)                             │
│              │                                                                         │
│              ▼                                                                         │
│    [Hospital PACS / VNA]                                                               │
│              │                                                                         │
│       ┌──────┴─────────────────────────────────────────┐                               │
│       ▼ (Standard Care - Active Path)                  ▼ (Passive Auto-Forward)        │
│  [Emergency Worklist FIFO]                     [DICOM-TLS Edge Gateway Port 2762]      │
│       │                                                │                               │
│       ▼                                                ▼                               │
│  [Attending Radiologist Signs Report]          [PS 3.15 Annex E Tag De-Identification] │
│       │                                                │                               │
│       ▼                                                ▼                               │
│  [Radiology Information System (RIS)]          [HMAC-SHA256 Pseudonymisation]          │
│       │                                                │                               │
│       │                                                ▼ (mTLS 1.3 Pipe)               │
│       │                                ┌───────────────────────────────┐               │
│       │                                │  SEWA XAI SHADOW INGESTION    │               │
│       │                                ├───────────────────────────────┤               │
│       │                                │ • Zero-Label AdaBN Adaptation │               │
│       │                                │ • Relative Mahalanobis OOD    │               │
│       │                                │ • INT8 CNN Feature Extraction │               │
│       │                                │ • MC-Dropout Epistemic Var    │               │
│       │                                │ • Conformal Gate (λ = 0.0298) │               │
│       │                                │ • Masked HiResCAM Heatmap     │               │
│       │                                └───────────────┬───────────────┘               │
│       │                                                │                               │
│       │                                                ▼                               │
│       │                                [Immutable Audit Database Ledger]               │
│       │                                (Cryptographically Timestamped)                 │
│       │                                                │                               │
│       └───────────────────────┬────────────────────────┘                               │
│                               ▼                                                        │
│             [INDEPENDENT 3-READER ADJUDICATION PANEL]                                  │
│             (Post-Hoc Double Reading + Majority Arbitration)                           │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

### 6.2 Strict Shadow-Mode Guarantees
1. **Zero Display to Treating Teams**: All AI classification scores, triage priority queues, and HiResCAM heatmaps are written strictly to an encrypted research database ledger. No user interface, pop-up alert, or RIS flag is presented to emergency physicians, triage nurses, or attending radiologists during active clinical care.
2. **Zero Diagnostic Interference**: Patient diagnosis, admission, emergency transfer, and clinical interventions remain 100% determined by standard NHS clinical pathways and attending radiologists.
3. **No Direct Interventional Risk**: Because the software does not influence clinical decisions, investigational device risk to participating patients is non-existent.

---

## 7. Study Population, Eligibility & Sampling Protocol

### 7.1 Target Setting
Participating acute NHS Foundation Trusts equipped with Emergency Departments, Stroke Units, and Major Trauma Centres in the West Midlands and North East and North Cumbria regions.

### 7.2 Eligibility Criteria
* **Inclusion Criteria**:
  1. Consecutive patients aged $\ge 18$ years presenting to participating Emergency Departments or acute hospital wards.
  2. Undergoing routine, clinically indicated non-contrast axial head CT (NCCT) for suspected acute intracranial pathology (head trauma, stroke, sudden severe headache, acute neurological deficit, altered mental status).
  3. Reconstructed volumetric series covering the entire intracranial vault (skull base to vertex).
  4. Axial slice thickness $\le 5.0$ mm.
* **Exclusion Criteria**:
  1. Contrast-enhanced head CT, CT angiography (CTA), or CT perfusion (CTP) series.
  2. Paediatric patients (aged $< 18$ years).
  3. Non-axial acquisitions (coronal or sagittal reformations only).
  4. Massive acquisition artifacts rendering the examination completely uninterpretable by the attending NHS radiologist (e.g., severe gross motion, metallic foreign body scatter).
  5. Truncated or incomplete stacks containing $< 8$ intracranial slices.
  6. Patients with an active National Data Opt-Out preference recorded on NHS spine.

### 7.3 Consecutive Unselected Sampling
To prevent selection bias, spectrum bias, or retrospective cherry-picking:
* The hospital PACS auto-router will forward **every consecutive non-contrast head CT** matching the modality and body-part DICOM header filters (`Modality == "CT"` and `BodyPartExamined == "HEAD"`).
* Scans will be enrolled chronologically 24 hours a day, 7 days a week, capturing routine day-shift, twilight, and out-of-hours weekend emergency workflows.

---

## 8. Sample Size Determination & Statistical Power Calculations

### 8.1 Mathematical Power Model
Sample size determination was calculated in accordance with Flahault et al. (2005) for diagnostic sensitivity verification with a pre-specified non-inferiority margin:

$$n_{\text{pos}} = \frac{Z_{1-\alpha/2}^2 \cdot P \cdot (1 - P)}{W^2}$$

* **Target Sensitivity ($P$)**: $96.0\%$
* **Acceptable Confidence Interval Half-Width ($W$)**: $\pm 3.0\%$ (targeting a lower 95% confidence limit $> 92.0\%$, comfortably exceeding the $90.0\%$ non-inferiority threshold)
* **Significance Level ($\alpha$)**: $0.05$ (two-sided, $Z_{0.975} = 1.96$)
* **Calculated Minimum Positive Sample**: **$n_{\text{pos}} = 164$ confirmed acute ICH cases**.

### 8.2 Total Cohort Size
Based on published NHS England emergency head CT audit data and regional trauma registry baselines, the expected prevalence of acute Intracranial Haemorrhage among adult emergency non-contrast head CTs is approximately **$14.0\%$ to $15.0\%$**:

$$N_{\text{total}} = \frac{n_{\text{pos}}}{\text{Prevalence}} = \frac{164}{0.14} \approx 1,171 \text{ examinations}$$

To accommodate a $2.5\%$ rate of technical exclusions (motion artifacts, truncated slices) and ensure robust statistical power ($> 90\%$) across all secondary endpoints:
* **Target Enrolment**: **$N = 1,200$ consecutive unselected head CT examinations** (yielding $\ge 168$ confirmed positive ICH cases and $\ge 1,000$ true negative examinations).
* **Technical Run-In Cohort**: The first $100$ consecutive scans will serve as a technical commissioning run-in phase to verify DICOM transmission integrity, de-identification correctness, and automated latency, and will be analyzed separately from the primary confirmatory cohort.

---

## 9. Reference Standard & 3-Reader Arbitration Protocol

### 9.1 Overview of Ground Truth Architecture
Diagnostic performance cannot rely solely on the initial attending radiology report, which may be subject to out-of-hours fatigue or reporting discrepancies. Ground truth is established via an **independent, blinded three-reader panel of UK GMC-registered Consultant Neuroradiologists**:

```
[De-Identified DICOM Examination]
                │
        ┌───────┴───────┐
        ▼               ▼
  [Reader 1 (NR)]  [Reader 2 (NR)] (Independent Blinded Review)
        │               │
        └───────┬───────┘
                ▼
        [Concordance Check]
         ├── Concordant Positive ──► Definite Ground Truth Positive (with Subtypes)
         ├── Concordant Negative ──► Definite Ground Truth Negative
         └── Discordant (Pos vs Neg or Subtype Disagreement)
                │
                ▼
        [Reader 3 (Senior NR Arbitrator)] (Independent Blinded Adjudication)
                │
                ▼
        [Majority Consensus (2 of 3 Readers)] ──► Statutory Study Ground Truth
                │
                ▼
        [30-Day EHR Clinical Verification] (Confirm operative / repeat CT correlation)
```

### 9.2 Reader Qualifications & Blinding Protocol
1. **Qualifications**: All panel readers must be GMC-registered Consultant Radiologists with subspecialty neuroradiology certification and a minimum of 5 years of consultant experience in acute stroke and trauma imaging.
2. **Blinding**:
   - Readers are completely blinded to the AI triage classification, risk score, and HiResCAM heatmap.
   - Readers are blinded to each other's interpretations.
   - Readers are provided only with the de-identified scan and standard clinical requisition text (e.g., "78M, collapse, left-sided weakness, on apixaban").
3. **Discrepancy Arbitration**: If Reader 1 and Reader 2 disagree on either haemorrhage presence (positive vs negative) or subtype classification (e.g., SAH vs contusion), Reader 3 performs independent adjudication. The consensus of two out of three readers establishes definitive ground truth.
4. **30-Day Clinical Verification**: For all discordant or borderline examinations, the research fellow reviews the patient's 30-day electronic health record (subsequent CT/MRI, neurosurgical operative notes, discharge summaries) to confirm clinical truth.

---

## 10. Investigational Medical Device Specification

### 10.1 Hardware & Software Execution Environment
* **Software Version**: SEWA AI Triage Engine v2.0 (`classifier_v2a1.pt`).
* **Runtime**: CPU-optimized ONNX Runtime (INT8 quantized execution; $< 1.5$ seconds per 30-slice scan on 8-core Intel Xeon/AMD EPYC CPU; zero GPU dependency).
* **Container Environment**: Docker / OCI containerized microservice running within a sovereign NHS trust DMZ or UK-hosted secure private cloud (Azure UK South).

### 10.2 Input Pre-Processing & 3-Window Encoding
Each raw DICOM slice (512x512 matrix in Hounsfield Units) is dynamically windowed into three clinically standard neuro-radiology windows:
1. **Brain Window (Channel 0)**: Level = +40 HU, Width = 80 HU (evaluates gray-white matter differentiation and parenchymal oedema).
2. **Subdural Window (Channel 1)**: Level = +75 HU, Width = 130 HU (optimizes contrast for acute subdural and epidural haematomas).
3. **Bone Window (Channel 2)**: Level = +600 HU, Width = 2800 HU (identifies calvarial and skull base fractures).

### 10.3 Nine-Layer Metacognition Clinical Safety Architecture
1. **Layer 1: DICOM Integrity & Truncation Check**: Rejects corrupt headers, invalid transfer syntaxes, or incomplete intracranial coverage ($< 8$ slices).
2. **Layer 2: Test-Time Zero-Label AdaBN Domain Adaptation**: Dynamically updates running mean and variance statistics across scanner batches, neutralizing scanner vendor drift without label supervision.
3. **Layer 3: EfficientNet-B0 Convolutional Backbone**: Extracts 1,280-dimensional latent embedding vectors across each slice.
4. **Layer 4: Relative Mahalanobis Distance (RMD) OOD Detector**: Measures feature distance against normal class-conditional Gaussian distributions. If $RMD > \tau_{\text{ood}} = 52.05$, the scan is flagged as Out-of-Distribution (OOD) and forced to human escalation.
5. **Layer 5: Monte Carlo Dropout Epistemic Uncertainty**: Executes $N = 30$ stochastic forward passes with active dropout ($p = 0.2$). Epistemic variance $\sigma^2_{\text{epi}} > \tau_{\text{epi}} = 3.50\times 10^{-4}$ triggers escalation.
6. **Layer 6: Temperature Scaling Calibration**: Scales logit outputs to ensure true posterior probabilities match empirical accuracy.
7. **Layer 7: Split Conformal Risk Control Gating**: Applies pre-registered threshold $\lambda = 0.0298$ derived under Bates et al. (2021) finite-sample bounds. Only scans scoring strictly $< \lambda$ with zero OOD flags can qualify for normal prioritization.
8. **Layer 8: Anatomically-Masked HiResCAM Explainability**: High-resolution class activation maps computed from the final convolutional feature maps, filtered by a morphological parenchymal mask ($0$ to $+85$ HU) that suppresses calvarial bone gradient artifacts.
9. **Layer 9: Fail-Closed Escalation Protocol**: Any exception, timeout, or mathematical conflict immediately defaults the scan to **PRIORITY HUMAN REVIEW**.

---

## 11. Data Protection, Anonymisation & Information Governance

### 11.1 Edge De-Identification Standard (DICOM PS 3.15 Annex E)
All de-identification occurs entirely **inside the NHS Trust firewall** at the local edge gateway before any data leaves the trust environment:

| DICOM Attribute | Tag | De-Identification Action |
| :--- | :---: | :--- |
| **Patient Name** | `(0010,0010)` | **STRIPPED & PURGED** |
| **Patient ID / NHS Number** | `(0010,0020)` | **HMAC-SHA256 PSEUDONYMIZED** |
| **Patient Birth Date** | `(0010,0030)` | **CONVERTED TO AGE IN YEARS** |
| **Study Instance UID** | `(0020,000D)` | **ONE-WAY PSEUDO-UID GENERATION** |
| **Series Instance UID** | `(0020,000E)` | **ONE-WAY PSEUDO-UID GENERATION** |
| **Institution Name / Address**| `(0008,0080)` | **REPLACED WITH TRUST SITE CODE** |
| **Referring Physician** | `(0008,0090)` | **STRIPPED & PURGED** |
| **Slice Thickness** | `(0018,0050)` | **RETAINED** (Clinical metadata) |
| **KVP / Tube Current** | `(0018,0060)` | **RETAINED** (Technical metadata) |
| **Reconstruction Diameter** | `(0018,1100)` | **RETAINED** (Scaling metadata) |

### 11.2 Pseudonymisation Key Escrow & Salt Management
* The HMAC-SHA256 pseudonymisation key is generated using a cryptographically secure random salt held exclusively in an encrypted hardware key escrow managed by the NHS Trust Information Governance team.
* **SEWA AI engineers and researchers have zero access to the unlinking key.** Re-identification can only occur under strict Trust Caldicott Guardian authorization for verified clinical safety audits.

### 11.3 Statutory Legal Basis under UK GDPR & DPA 2018
* **Article 6(1)(e)**: Processing is necessary for the performance of a task carried out in the public interest (NHS health research and clinical quality improvement).
* **Article 9(2)(j)**: Processing of special category health data is necessary for archiving purposes in the public interest, scientific or historical research purposes, in accordance with **Section 19 of the Data Protection Act 2018**.

### 11.4 Section 251 Exemption & Consent Waiver Justification
In accordance with the Health Service (Control of Patient Information) Regulations 2002 (Regulation 5), a Section 251 exemption / waiver of consent is justified because:
1. **Impracticability**: Obtaining prospective consent in acute emergency stroke and head trauma presentations is clinically impossible without introducing catastrophic sampling bias.
2. **Zero Patient Risk**: The study is strictly observational and shadow-mode; patient care is unaltered.
3. **Public Benefit**: Rapid triage directly mitigates stroke and trauma morbidity across the NHS.

---

## 12. Clinical Risk Management & Digital Safety (DCB0129 / DCB0160)

### 12.1 Clinical Safety Roles
* **Manufacturer Clinical Safety Officer (CSO)**: Dr. [Safety Lead Name], MBBS, MSc (GMC registered), maintaining the statutory DCB0129 Clinical Safety Case Report (CSCR) and Hazard Log.
* **Host NHS Trust CSO**: Dr. [Trust CCIO Name], MBChB, FRCR, responsible for local trust deployment safety compliance under DCB0160.

### 12.2 Study Hazard Log Summary

| Hazard ID | Hazard Description | Pre-Mitigation Risk | Engineered Mitigations in SEWA-SHADOW-1 | Residual Risk |
| :--- | :--- | :---: | :--- | :---: |
| **HAZ-001** | False Negative Triage: Algorithm fails to flag subtle bleed. | **HIGH (4C)** | • Split Conformal Risk Control ($\lambda = 0.0298$, target FNR $\le 5\%$)<br>• Secondary OOD and Epistemic gates<br>• Shadow mode: 100% human reporting unchanged | **LOW (1E)** |
| **HAZ-002** | Misattribution: Heatmap highlights artifact instead of bleed. | **MEDIUM (3C)** | • Anatomically-Masked HiResCAM (HU 0 to +85 bone suppression)<br>• 3-Reader panel review of all heatmaps | **LOW (1E)** |
| **HAZ-003** | Ingestion Failure: Corrupted DICOM stack crashes pipeline. | **MEDIUM (3B)** | • Layer 1 DICOM parser with 100% fail-closed exception trap<br>• Automated health-check heartbeat | **LOW (1E)** |
| **HAZ-004** | Accidental Clinical Leakage: Shadow alerts displayed to clinician. | **HIGH (4B)** | • Complete network segregation<br>• Read-only PACS listener on Port 2762; zero outbound RIS integration | **NEGLIGIBLE (1F)** |
| **HAZ-005** | Scanner Drift: New scanner model causes performance degradation. | **MEDIUM (3C)** | • Zero-Label AdaBN realigns batch normalization statistics<br>• Daily drift telemetry monitoring | **LOW (1E)** |

### 12.3 "Break-Glass" Duty of Candour Escalation Procedure
Even though the study operates in shadow mode, patient safety remains paramount. If during research double-reading an independent study neuroradiologist identifies a **previously unreported life-threatening acute haemorrhage or mass-effect herniation** that was missed in standard NHS emergency care:
1. The study radiologist immediately contacts the Chief Investigator.
2. The CI activates the Trust Caldicott Guardian "Break-Glass" unlinking protocol.
3. The clinical case is escalated to the on-duty NHS Consultant Radiologist and treating clinical team within **60 minutes** under statutory NHS Duty of Candour obligations.

---

## 13. Statistical Analysis Plan (SAP) Summary

### 13.1 Primary Endpoint Analysis
* **Clinical Sensitivity**: Calculated as $\text{TP} / (\text{TP} + \text{FN})$ against the 3-reader ground truth. A two-sided 95% Clopper-Pearson exact binomial confidence interval will be constructed. Success is declared if the lower 95% confidence limit exceeds $90.0\%$.
* **Time-to-Notification Delta**: Computed as $T_{\text{RIS}} - T_{\text{AI}}$. Summary statistics (median, interquartile range, mean, standard deviation) will be evaluated, with non-parametric Wilcoxon signed-rank testing.

### 13.2 Secondary Accuracy Metrics
* **Specificity**: Calculated as $\text{TN} / (\text{TN} + \text{FP})$ with Wilson score intervals.
* **Positive and Negative Predictive Values**: Calculated at observed cohort prevalence and modeled across regional prevalence ranges (10% to 20%).
* **Receiver Operating Characteristic (ROC)**: Empirical ROC curve constructed across all decision thresholds; AUROC calculated with 95% confidence intervals using DeLong's non-parametric method.

### 13.3 Subgroup Fairness Audit (CORE20PLUS5)
* Disparate Impact Ratios and Equalized Odds evaluated across Age, Sex, IMD Deprivation Quintile, and Ethnicity.
* Performance parity declared if the absolute sensitivity delta across demographic subgroups is $\le 5.0\%$ ($p > 0.05$, Fisher's exact test).

---

## 14. Trial Governance & Oversight Committees

```
┌────────────────────────────────────────────────────────────────────────┐
│                      TRIAL STEERING COMMITTEE (TSC)                    │
│    (Independent Chair, Academic CI, Sponsor CSO, Trust CCIO, PPIE)     │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
         ┌──────────────────────────┴──────────────────────────┐
         ▼                                                     ▼
┌─────────────────────────────────┐   ┌──────────────────────────────────┐
│ INDEPENDENT DATA MONITORING     │   │ 3-READER EXPERT NEURORADIOLOGY   │
│ COMMITTEE (IDMC)                │   │ ARBITRATION PANEL                │
├─────────────────────────────────┤   ├──────────────────────────────────┤
│ • Independent Biostatistician   │   │ • Blinded Double Reading         │
│ • Unblinded Safety Reviews      │   │ • Discrepancy Adjudication       │
│ • Stopping Rule Governance      │   │ • 30-Day EHR Clinical Review     │
└─────────────────────────────────┘   └──────────────────────────────────┘
```

1. **Trial Steering Committee (TSC)**: Meets monthly to review enrollment rates, DICOM transmission integrity, protocol compliance, and operational milestones.
2. **Independent Data Monitoring Committee (IDMC)**: An independent biostatistician and senior neuroradiologist review safety metrics and pipeline fail-closed rates after the first 300, 600, and 900 enrolled examinations.

---

## 15. Ethical Considerations, Public Transparency & PPIE

### 15.1 Patient & Public Involvement and Engagement (PPIE)
* Co-developed in consultation with the **Stroke Association (West Midlands)** and **Headway UK (Brain Injury Association)**.
* A Patient and Public Advisory Panel (PPAP) of 8 stroke and trauma survivors will review public-facing communication materials and contribute to the plain-language summary of results.

### 15.2 Public Transparency & Opt-Out Notifications
* Clear, accessible patient information posters explaining the shadow-mode evaluation of emergency diagnostic software will be displayed in Emergency Department waiting rooms and Radiology waiting areas.
* Scans for any patient who has registered an active preference via the **NHS National Data Opt-Out service** will be automatically screened and excluded at the edge gateway before pseudonymisation.

---

## 16. Dissemination, Publication Policy & Open Science

1. **Trial Registration**: Pre-registered on **ISRCTN** and **ClinicalTrials.gov** prior to the enrollment of the first clinical examination.
2. **Open Access Publication**: The primary study findings will be published in a leading peer-reviewed open-access journal (*The Lancet Digital Health*, *Radiology*, or *BMJ Health & Care Informatics*) under a Creative Commons Attribution (CC-BY 4.0) licence.
3. **No Commercial Veto**: The Academic Co-Sponsor and Chief Investigator retain the unrestricted right to publish the clinical outcomes, regardless of whether results confirm or refute the study hypotheses.
4. **Open Data Deposition**: Fully anonymised statistical confusion tables, calibration curves, and performance matrices will be deposited in an open academic repository (Zenodo) upon peer-reviewed publication.

---

## 17. Finance, Indemnity & Intellectual Property

1. **Study Funding**: Storegrill Inc Ltd / SEWA AI funds all technical deployment costs, DICOM edge gateway appliances, independent neuroradiology panel arbitration sessions, and university research overheads via Full Economic Costing (fEC).
2. **No Clinical Excess Treatment Costs (ETCs)**: As the study operates in silent shadow mode, no clinical treatments or patient visits are added, resulting in zero ETCs for participating NHS trusts.
3. **Indemnity**: Standard NHS Research Indemnity (ABPI / NHS Commercial Clinical Trial Agreement framework) is maintained, supported by SEWA AI product liability and software negligence insurance.
4. **Intellectual Property**:
   * **Background IP**: All pre-existing algorithmic models, weights, software architectures, and patent applications remain the exclusive property of SEWA AI.
   * **Foreground IP**: Clinical ground truth annotations and scholarly manuscripts are jointly owned; the academic institution retains royalty-free licences for non-commercial educational and research use.

---

## 18. Appendices

### Appendix A: Schedule of Study Milestones
* **Month 1**: Institutional sign-offs, IRAS / HRA ethics submission, Caldicott Guardian approval.
* **Month 2**: DICOM-TLS edge gateway commissioning on Port 2762; C-ECHO verification; 100-scan technical run-in phase.
* **Month 3–5**: Prospective patient enrollment ($N = 1,200$ consecutive emergency head CTs).
* **Month 6**: Blinded 3-reader panel independent double-reading and arbitration completion.
* **Month 7**: Statistical analysis lock, IDMC sign-off, and draft manuscript preparation.
* **Month 8**: Primary manuscript submission to peer-reviewed medical journal and NICE ESF Tier C dossier finalization.

### Appendix B: Statutory References & Standards
1. Bates, S., et al. (2021). *Distribution-free, risk-controlling prediction sets*. Journal of the ACM.
2. Angelopoulos, A. N., et al. (2022). *Learn to control risk: A gentle introduction*. Foundations and Trends in Machine Learning.
3. Vasey, B., et al. (2022). *Reporting guideline for the early stage clinical evaluation of decision support systems driven by artificial intelligence: DECIDE-AI*. The Lancet Oncology.
4. Cruz Rivera, S., et al. (2020). *Guidelines for clinical trial protocols for interventions involving artificial intelligence: the SPIRIT-AI extension*. The Lancet Digital Health.
5. National Institute for Health and Care Excellence (NICE). (2022). *Evidence standards framework (ESF) for digital health technologies*.
6. NHS Digital. (2022). *DCB0129: Clinical Risk Management: its Application in the Deployment and Use of Health IT Systems*.
7. British Standards Institution (BSI). (2020). *BS EN 62304:2006+A1:2015: Medical device software — Software lifecycle processes*.
8. British Standards Institution (BSI). (2019). *BS EN ISO 14971:2019: Medical devices — Application of risk management to medical devices*.

---
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`
"""

def main():
    print("=" * 80)
    print("SEWA AI — GENERATING INSTITUTIONAL SPIRIT-AI PROTOCOL (SEWA-SHADOW-1)")
    print("Marking: FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.")
    print("=" * 80)

    # 1. Write to Pillar 1 DOC-01
    doc01_md = P1_DIR / "DOC-01_IRAS_Full_Clinical_Study_Protocol.md"
    doc01_docx = P1_DIR / "DOC-01_IRAS_Full_Clinical_Study_Protocol.docx"
    doc01_pdf = P1_DIR / "DOC-01_IRAS_Full_Clinical_Study_Protocol.pdf"

    print(f"\n[1/3] Writing DOC-01 in Pillar 1: {doc01_md}")
    doc01_md.write_text(PROTOCOL_TEXT, encoding="utf-8")
    build_docx(doc01_md, doc01_docx, LOGO_PATH)
    build_pdf(doc01_md, doc01_pdf, LOGO_PATH)

    # 2. Write to Master Protocol MD in docs/clinical/
    print(f"\n[2/3] Writing Master Protocol: {MASTER_MD}")
    MASTER_MD.write_text(PROTOCOL_TEXT, encoding="utf-8")

    # 3. Write to NIHR RRDN Partner Pack
    nihr_md = NIHR_DIR / "SEWA_AI_IRAS_Full_Clinical_Study_Protocol_SEWA-SHADOW-1.md"
    nihr_docx = NIHR_DIR / "SEWA_AI_IRAS_Full_Clinical_Study_Protocol_SEWA-SHADOW-1.docx"
    nihr_pdf = NIHR_DIR / "SEWA_AI_IRAS_Full_Clinical_Study_Protocol_SEWA-SHADOW-1.pdf"

    print(f"\n[3/3] Writing NIHR RRDN Protocol Deliverable: {nihr_md}")
    nihr_md.write_text(PROTOCOL_TEXT, encoding="utf-8")
    build_docx(nihr_md, nihr_docx, LOGO_PATH)
    build_pdf(nihr_md, nihr_pdf, LOGO_PATH)

    print("\n" + "=" * 80)
    print("COMPREHENSIVE PROTOCOL GENERATION COMPLETE!")
    print(f"DOC-01 DOCX: {os.path.getsize(doc01_docx):,} bytes")
    print(f"DOC-01 PDF:  {os.path.getsize(doc01_pdf):,} bytes")
    print(f"NIHR PDF:    {os.path.getsize(nihr_pdf):,} bytes")
    print("=" * 80)

if __name__ == "__main__":
    main()

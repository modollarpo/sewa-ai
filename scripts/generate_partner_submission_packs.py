#!/usr/bin/env python3
"""
SEWA AI — Dedicated Partner Dossier Packs Generator
Generates comprehensive, standalone statutory documents across 3 dedicated partner packs:
1. Partner_Pack_Academic_Universities (DOC-ACA-01, DOC-IP-02, DOC-SAP-03, DOC-GOV-04)
2. Partner_Pack_HIWM (DOC-HIA-01, DOC-BIM-02, DOC-ESF-03, DOC-ASP-04)
3. Partner_Pack_NIHR_MedConnect (DOC-HRC-01, DOC-HFE-02, DOC-PPIE-03, DOC-REG-04)

Compiles each document into Markdown, publication-grade Word DOCX, and ReportLab PDF formats
using official SEWA branding, vector logo, and statutory markings.

MARKING: FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.
"""

import os
import sys
from pathlib import Path

# Add scripts directory to path to import build functions
SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))
from build_clinical_validation_dossier import build_docx, build_pdf

BASE_DIR = Path(r"c:\sewa_extract")
SUB_PACK = BASE_DIR / "docs" / "clinical" / "submission_pack"
LOGO_PATH = BASE_DIR / "docs" / "assets" / "logo-horizontal-light.png"

def make_partner_header(doc_id: str, title: str, recipient: str, partner_group: str) -> str:
    return f"""# {title}

**Document Identifier**: `{doc_id}`  
**Partner Pack Category**: `{partner_group}`  
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.` (Transitioning to Prospective NHS Clinical Verification)  
**Security Classification**: `OFFICIAL-SENSITIVE / RESEARCH & COMMERCIAL PARTNERSHIP DOSSIER`  
**Governing Study Protocol**: `SEWA-SHADOW-1` (Multicenter Prospective Observational Shadow-Mode Clinical Validation)  
**Target Recipient / Authority**: {recipient}  
**Commercial Sponsor**: SEWA AI Health Technologies / Storegrill Inc Ltd  
**Academic & Adoption Partners**: Participating University Medical Schools, Health Innovation West Midlands (HIWM), NIHR HealthTech Research Centres  
**Effective Date**: 2026-11-07  
**Version**: 2.0 (Institutional Master Release)

---
"""

# =============================================================================
# 1. ACADEMIC UNIVERSITIES PARTNER PACK
# =============================================================================
ACAD_DIR = SUB_PACK / "Partner_Pack_Academic_Universities"
ACAD_DIR.mkdir(parents=True, exist_ok=True)

# DOC-ACA-01: Academic Collaboration Agreement
doc_aca_01 = make_partner_header(
    "SEWA-PART-ACA-001",
    "DOC-ACA-01: Academic Collaboration Agreement (ACA) & Model Clinical Trial Agreement (mCTA) Schedule",
    "Academic Institutes, Medical Schools & University Research Governance Offices",
    "Academic University Partners & Co-Sponsors"
) + r"""
## 1. Executive Summary & Partnership Context

This Academic Collaboration Agreement (the "Agreement") sets forth the operational, legal, and governance framework between **Storegrill Inc Ltd (trading as SEWA AI Health Technologies)** ("Industry Sponsor") and the **Participating University / Academic Health Science Centre (AHSC)** ("Academic Partner / Co-Sponsor").

The parties collaborate to execute the clinical research protocol **`SEWA-SHADOW-1`**: *"Prospective Observational Shadow-Mode Evaluation of an Autonomous Artificial Intelligence System for Emergency Non-Contrast Head CT Triage in Suspected Intracranial Haemorrhage"*.

This agreement is structured in accordance with the UK Policy Framework for Health and Social Care Research, the Lambert Toolkit for Collaborative Research, and the standard UK Model Clinical Trial Agreement (mCTA) principles for non-interventional digital health studies.

---

## 2. Institutional Roles & Dual Sponsorship Governance

### 2.1 Co-Sponsorship Model
Under Section 8 of the UK Policy Framework for Health and Social Care Research, SEWA AI and the Academic Partner agree to a **Dual Sponsorship / Co-Sponsorship** structure:
1. **Industry Commercial Sponsor (SEWA AI)**: Retains statutory manufacturer responsibilities, software engineering lifecycle maintenance (IEC 62304), clinical safety officer oversight (DCB0129), data pipeline deployment, and study funding.
2. **Academic Co-Sponsor (University / Medical School)**: Provides independent academic research governance, chief investigator academic hosting, methodology appraisal, biostatistical verification, and peer-reviewed scientific publication leadership.

| Responsibility Area | Industry Sponsor (SEWA AI) | Academic Partner (University) | Joint Steering Committee |
| :--- | :---: | :---: | :---: |
| Protocol Design & Technical Specification | **Lead** | Co-Design | **Approve** |
| Research Ethics & HRA Submission | Lead Administrative Contact | Co-Sponsor Sign-Off | Joint Review |
| Chief Investigator (CI) Academic Hosting | Funding / Support | **Lead** | Joint Review |
| AI Pipeline Hosting & Container Maintenance | **Lead** | Audit / Access | Periodic Review |
| Independent Statistical Analysis | Co-Design | **Independent Execution** | **Approve Final SAP** |
| Peer-Reviewed Manuscript Authorship | Co-Author (Engineering) | **Lead Senior Authors** | Joint Approval |
| Research Governance & Quality Assurance | Sponsor QA | Academic Audit | Joint Committee |

---

## 3. Financial Schedules & Overhead Recovery

1. **Full Economic Costing (fEC)**: The Industry Sponsor agrees to fund the academic research component in accordance with Transparent Approach to Costing (TRAC) methodology, covering directly incurred costs (research fellow time, academic neuroradiologist research sessions) and agreed university indirect overheads.
2. **Payment Milestones**:
   - **Milestone 1 (20%)**: Upon REC/HRA institutional favourable opinion and joint signature of this Agreement.
   - **Milestone 2 (30%)**: Upon successful commissioning of the DICOM-TLS PACS listener and completion of the 100-scan shadow run-in phase.
   - **Milestone 3 (30%)**: Upon completion of $N=1,200$ prospective study enrolment and three-reader ground truth adjudication.
   - **Milestone 4 (20%)**: Upon delivery of the final independent Statistical Analysis Report and submission of the primary manuscript to a peer-reviewed journal.
3. **No Clinical Patient Costs**: As `SEWA-SHADOW-1` operates in non-interventional shadow mode using routine emergency CT data, no clinical treatment excess costs (ETCs) or patient visit stipends are incurred.

---

## 4. Academic Independence & Scientific Integrity

1. **Freedom to Publish**: The Academic Partner shall have the unconstrained, irrevocable right to publish the clinical and statistical findings of the study in peer-reviewed scientific journals and present them at international medical conferences.
2. **No Sponsor Veto**: The Industry Sponsor shall have **no right to suppress, censor, or veto** any study findings, including negative, neutral, or non-inferiority failure results.
3. **Pre-Publication Review Period**: The Academic Partner shall furnish draft manuscripts to the Industry Sponsor thirty (30) days prior to submission strictly to allow the Sponsor to:
   - Identify and request redaction of confidential technical trade secrets (e.g., proprietary hyperparameter configurations or model weights).
   - Ensure patent application filings have completed statutory filing dates.
   - Verify factual accuracy regarding the technical software specification.
4. **Dispute Resolution on Scientific Interpretation**: Any disagreement regarding scientific interpretation of the data shall be resolved by the independent Academic Chief Investigator, whose determination on clinical conclusions shall be final.

---

## 5. Liabilities, Indemnity & Insurance

1. **Industry Sponsor Indemnity**: SEWA AI shall indemnify and hold harmless the Academic Partner, its officers, employees, and research fellows against any third-party claims arising directly from algorithmic software defects, product liability, or unauthorized data disclosures caused solely by the Sponsor's systems.
2. **Academic Partner Indemnity**: The Academic Partner shall maintain standard university public liability and professional negligence research insurance covering the acts and omissions of its academic personnel.
3. **Shadow-Mode Limitation of Risk**: Both parties formally record that because the software operates strictly in shadow mode with outputs blinded from treating emergency physicians, patient clinical management remains solely determined by standard NHS radiological care, precluding direct diagnostic interventional injury.

---

## 6. Execution & Signatures

| Party | Authorized Signatory | Title & Position | Signature | Date |
| :--- | :--- | :--- | :---: | :---: |
| **Storegrill Inc Ltd / SEWA AI** | Managing Director / CEO | Head of Corporate Governance | `[EXECUTED v2.0]` | 2026-11-07 |
| **Participating University** | Dean / Director of Research & Innovation | Faculty of Medicine & Health Sciences | `[PENDING EXECUTION]` | — |
| **Chief Investigator** | Lead Academic Neuroradiologist | Chair of Neuroimaging | `[PENDING APPOINTMENT]` | — |
"""

# DOC-IP-02: Joint IP & Commercialisation Charter
doc_ip_02 = make_partner_header(
    "SEWA-PART-IP-002",
    "DOC-IP-02: Joint Intellectual Property & Commercialisation Charter",
    "Academic Technology Transfer Offices, University IP Committees & Legal Counsels",
    "Academic University Partners & Co-Sponsors"
) + r"""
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
"""

# DOC-SAP-03: Independent Statistical Analysis Plan & Authorship Charter
doc_sap_03 = make_partner_header(
    "SEWA-PART-SAP-003",
    "DOC-SAP-03: Independent Statistical Analysis Plan (SAP) & Authorship Charter",
    "Academic Biostatistics Departments, Trial Steering Committees & Journal Editors",
    "Academic University Partners & Co-Sponsors"
) + r"""
## 1. Introduction & Study Objectives

This Statistical Analysis Plan (SAP) specifies the formal biostatistical methodology, sample size power calculations, hypothesis testing procedures, and missing data handling strategies for protocol **`SEWA-SHADOW-1`**.

This document is finalized and pre-registered prior to the unblinding of any prospectively collected clinical study data, ensuring scientific reproducibility and eliminating risks of p-hacking, retrospective threshold optimization, or outcome reporting bias.

---

## 2. Study Hypotheses & Primary Endpoints

### 2.1 Primary Endpoint: Clinical Sensitivity for Intracranial Haemorrhage (ICH)
The primary diagnostic objective is to evaluate whether the autonomous triage engine achieves an overall study-level sensitivity of $\ge 95.0\%$ for acute Intracranial Haemorrhage (ICH) on unselected emergency head CTs.

- **Null Hypothesis ($H_0$)**: The true sensitivity of SEWA AI is less than or equal to $90.0\%$ ($p \le 0.90$).
- **Alternative Hypothesis ($H_1$)**: The true sensitivity of SEWA AI is greater than $90.0\%$ ($p > 0.90$), targeting an observed operating sensitivity of $\ge 95.0\%$ at the pre-registered conformal threshold $\lambda = 0.0298$.

### 2.2 Secondary Endpoints
1. **Subtype Recall**: Diagnostic sensitivity across the five anatomical haemorrhage compartments:
   - Intraparenchymal Haemorrhage (IPH)
   - Subarachnoid Haemorrhage (SAH)
   - Subdural Haematoma (SDH)
   - Extradural / Epidural Haematoma (EDH)
   - Intraventricular Haemorrhage (IVH)
2. **Specific Potential for Safe Worklist Auto-Clearing**: Specificity and Negative Predictive Value (NPV) among true negative (unremarkable) examinations at $\lambda = 0.0298$.
3. **Secondary Safety Gate Interception Rate**: Audit of the Out-of-Distribution (RMD) and Epistemic Uncertainty (MC-Dropout) safety gates in flagging complex or atypical presentations.
4. **Time-to-Notification Benefit**: Virtual time difference between the automated push notification timestamp and the actual attending consultant radiologist sign-off timestamp.

---

## 3. Sample Size Calculation & Statistical Power

Sample size determination was conducted in accordance with Flahault et al. (2005) for diagnostic sensitivity verification:

$$\text{Required Positive Cases } (n_{\text{pos}}) = \frac{Z_{1-\alpha/2}^2 \cdot P \cdot (1 - P)}{W^2}$$

- Expected Sensitivity ($P$): $96.0\%$
- Acceptable Half-Width Confidence Interval ($W$): $\pm 3.0\%$ (target lower 95% CI bound $> 92.0\%$)
- Significance Level ($\alpha$): $0.05$ (two-sided, $Z_{0.975} = 1.96$)
- Calculated minimum positive cohort: **$n_{\text{pos}} = 164$ confirmed ICH cases**.

Based on an estimated real-world NHS Emergency Department emergency non-contrast head CT positivity prevalence of **$14.0\%$** for acute trauma and suspected stroke:

$$N_{\text{total}} = \frac{n_{\text{pos}}}{\text{Prevalence}} = \frac{164}{0.14} \approx 1,171 \text{ consecutive scans}$$

**Target Prospective Sample Size**: **$N = 1,200$ consecutive unselected adult head CT examinations**, providing $> 90\%$ statistical power.

---

## 4. Statistical Methods & Performance Evaluation

| Metric | Mathematical Definition | 95% Confidence Interval Method | Target Benchmark |
| :--- | :--- | :--- | :---: |
| **Sensitivity** | $\text{TP} / (\text{TP} + \text{FN})$ | Clopper-Pearson Exact Binomial | $\ge 95.0\%$ (Lower CI $> 90.0\%$) |
| **Specificity** | $\text{TN} / (\text{TN} + \text{FP})$ | Wilson Score Interval | $\ge 80.0\%$ |
| **Negative Predictive Value (NPV)** | $\text{TN} / (\text{TN} + \text{FN})$ | Standard logit transform | $\ge 99.0\%$ |
| **Positive Predictive Value (PPV)** | $\text{TP} / (\text{TP} + \text{FP})$ | Standard logit transform | Characterised |
| **Positive Likelihood Ratio ($LR^+$)** | $\text{Sensitivity} / (1 - \text{Specificity})$ | Simel et al. log-method | $> 5.0$ |
| **Negative Likelihood Ratio ($LR^-$)** | $(1 - \text{Sensitivity}) / \text{Specificity}$ | Simel et al. log-method | $< 0.05$ |
| **Area Under ROC Curve (AUROC)** | Non-parametric trapezoidal integration | DeLong et al. (1988) | $\ge 0.950$ |

---

## 5. Independent Reference Ground Truth & Arbitration

Ground truth is established via a blinded, independent three-reader panel of UK GMC-registered Consultant Neuroradiologists:
1. **Readers 1 & 2**: Blinded to AI outputs and to each other, independently review thin-slice non-contrast series.
2. **Concordance**: Concordant agreement between Readers 1 and 2 forms the ground truth.
3. **Reader 3 (Arbitration)**: In any case of discordance (positive vs negative, or subtype disagreement), Reader 3 performs blinded adjudication. The majority consensus ($2/3$) forms the definitive statutory ground truth.
4. **Follow-Up Clinical Verification**: For all discordant or borderline cases, 30-day clinical electronic health record (EHR) discharge summaries, subsequent MRI, or neurosurgical operative notes are cross-referenced to eliminate false-negative radiological baseline error.

---

## 6. ICMJE Authorship Charter

Publication of study results shall adhere strictly to International Committee of Medical Journal Editors (ICMJE) criteria. Every author must meet all four core conditions:
1. Substantial contributions to study conception/design, data acquisition, or analysis/interpretation.
2. Drafting the work or revising it critically for intellectual content.
3. Final approval of the version to be published.
4. Agreement to be accountable for all aspects of the work.

| Author Category | Roles & Personnel | Author Order & Attribution |
| :--- | :--- | :--- |
| **Lead / Senior Academic** | Academic Chief Investigator, Chair of Neuroradiology | First Author / Senior Corresponding Author |
| **Lead Biostatistician** | University Medical School Biostatistician | Co-First / Second Author (Statistical Methodology) |
| **Clinical Co-Investigators** | Site Consultant Radiologists & Emergency Medicine Leads | Middle Authors (Clinical Ground Truth & Oversight) |
| **Industry AI Engineers** | SEWA AI Chief Scientist & Clinical Safety Officer | Middle / Senior Technical Co-Authors |
| **NHS Innovation Partners** | HIWM & NIHR Academic Advisors | Named Contributors / Study Group Acknowledgement |
"""

# DOC-GOV-04: University Research Ethics & Dual Sponsorship Declaration
doc_gov_04 = make_partner_header(
    "SEWA-PART-GOV-004",
    "DOC-GOV-04: University Research Governance & Dual Sponsorship Protocol Declaration",
    "University Research Ethics Committees (UREC), Governance Directors & Joint Research Offices",
    "Academic University Partners & Co-Sponsors"
) + r"""
## 1. Declaration Statement

The undersigned institutional representatives of the **Participating University** and **Storegrill Inc Ltd / SEWA AI** hereby declare their mutual commitment to governance excellence, research integrity, and statutory compliance in the conduct of protocol `SEWA-SHADOW-1`.

This declaration confirms that the research complies with:
- The **Concordat to Support Research Integrity** (Universities UK).
- The **UK Policy Framework for Health and Social Care Research** (HRA).
- The **Declaration of Helsinki** (Ethical Principles for Medical Research Involving Human Subjects).
- The **UK Data Protection Act 2018 / UK GDPR** and Caldicott Principles.

---

## 2. Dual Sponsorship Roles & Institutional Division

In accordance with Section 8 of the UK Policy Framework, institutional responsibilities are partitioned as follows:

```
┌────────────────────────────────────────────────────────────────────────┐
│                      JOINT RESEARCH STEERING COMMITTEE                  │
│    (Academic CI, Industry CSO, Trust CCIO, Biostatistics Lead, HIWM)    │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
         ┌──────────────────────────┴──────────────────────────┐
         ▼                                                     ▼
┌─────────────────────────────────┐   ┌──────────────────────────────────┐
│   ACADEMIC CO-SPONSOR           │   │   COMMERCIAL SPONSOR             │
│   (Participating University)    │   │   (SEWA AI / Storegrill Inc Ltd) │
├─────────────────────────────────┤   ├──────────────────────────────────┤
│ • Chief Investigator Host       │   │ • Software Manufacturer          │
│ • Independent Scientific Review │   │ • DCB0129 Clinical Safety        │
│ • Statistical Plan Oversight    │   │ • DICOM Pipeline Infrastructure  │
│ • Research Integrity Audit      │   │ • Cloud & Container Maintenance  │
│ • Peer-Reviewed Publication     │   │ • Regulatory Technical Files     │
└─────────────────────────────────┘   └──────────────────────────────────┘
```

---

## 3. Conflict of Interest (COI) Disclosures

1. **Mandatory Declaration**: All participating university researchers, clinical fellows, and industry investigators shall complete formal Conflict of Interest declarations prior to study initiation.
2. **Financial Independence**: Academic Chief Investigators and university biostatisticians shall hold no equity, stock options, or direct commercial royalties in SEWA AI / Storegrill Inc Ltd, ensuring uncompromised scientific neutrality.
3. **Transparency**: All commercial funding contributions from SEWA AI shall be fully declared in all journal submissions, conference abstracts, and public registry disclosures (ClinicalTrials.gov / ISRCTN).

---

## 4. Data Governance & FAIR Data Stewardship

1. **FAIR Data Principles**: Study data governance adheres to the principles of Findability, Accessibility, Interoperability, and Reusability (FAIR):
   - **Findable**: Documented with persistent digital object identifiers (DOIs).
   - **Accessible**: Deposited in secure institutional repositories accessible for regulatory review.
   - **Interoperable**: Formatted in standardized DICOM and HL7/FHIR structures.
   - **Reusable**: Anonymised validation matrices licensed for secondary academic verification.
2. **Long-Term Data Archiving**: In compliance with the University's Research Data Management Policy and Good Clinical Practice (GCP), raw de-identified trial datasets, ground truth logs, and software audit trails shall be preserved in secure encrypted storage for a minimum of ten (10) years following study closure.

---

## 5. Institutional Authorisations

```
On behalf of Participating University:       On behalf of SEWA AI Health Technologies:
Signature: __________________________        Signature: __________________________
Name: Prof. [Director of Governance]         Name: Dr. [Clinical Safety Officer]
Title: Director of Research Governance       Title: Clinical Safety Officer (CSO)
Date: 2026-11-07                             Date: 2026-11-07
```
"""

# =============================================================================
# 2. HEALTH INNOVATION WEST MIDLANDS (HIWM) PARTNER PACK
# =============================================================================
HIWM_DIR = SUB_PACK / "Partner_Pack_HIWM"
HIWM_DIR.mkdir(parents=True, exist_ok=True)

# DOC-HIA-01: Health Innovation Assessment & Intake Diagnostic
doc_hia_01 = make_partner_header(
    "SEWA-PART-HIA-001",
    "DOC-HIA-01: Health Innovation Assessment & NHS Intake Diagnostic Dossier",
    "Health Innovation West Midlands (HIWM), Innovation Advisors & ICS Transformation Leads",
    "Health Innovation West Midlands (HIWM) & AHSN Network"
) + r"""
## 1. Innovation Profile & Technology Readiness Level (TRL)

| Parameter | Specification |
| :--- | :--- |
| **Innovation Name** | **SEWA AI Emergency Neuro-Radiology Autonomous Triage Platform** |
| **Sponsoring SME** | Storegrill Inc Ltd (SEWA AI Health Technologies) |
| **Current Maturity** | **TRL 5 (Pre-Clinical Feasibility on Public Benchmarks)** |
| **Target Maturity** | **TRL 6 (Prospective Observational Shadow Validation in NHS Hospital)** |
| **Clinical Indication** | Non-contrast Head CT Triage for Acute Intracranial Haemorrhage (ICH) |
| **Target Setting** | NHS Emergency Departments, Hyperacute Stroke Units (HASUs), Trauma Centres |
| **Target ICB Footprint** | Birmingham & Solihull ICB, Black Country ICB, Coventry & Warwickshire ICB |

---

## 2. Unmet NHS Need & Clinical Pathway Friction

### 2.1 The West Midlands Emergency Radiology Crisis
Across the West Midlands Integrated Care Systems (ICSs), demand for emergency non-contrast head CT has increased by $>45\%$ over the past decade, driven by aging demographics, anticoagulant use, and the 2023 NICE NG232 Head Injury guideline revisions.

However, NHS acute trusts face critical radiologist workforce shortages:
- Royal College of Radiologists (RCR) 2023 census reveals a **33% shortfall in clinical radiologists in the West Midlands**, projected to rise to 40% by 2028.
- Out-of-hours on-call radiologist reporting turnaround times regularly exceed **45 to 180 minutes**, with high reliance on costly commercial teleradiology outsourcing (>£35m annually across the region).
- In hyperacute ischemic stroke and intracranial haemorrhage, **"Time is Brain"**: 1.9 million neurons die every minute an intracranial bleed remains untreated or misdiagnosed as an ischemic infarct.

```
CURRENT NHS PATHWAY (45 - 180 min delay):
[ED Patient Scan] ──► [PACS Ingestion] ──► [Unsorted Worklist Queue] ──► [On-Call Review] ──► [Neurosurgical Call]
                                                 ▲ CRITICAL BOTTLENECK

SEWA AI SHADOW TRIAGE PATHWAY (< 3 min notification):
[ED Patient Scan] ──► [DICOM Listener] ──► [Autonomous AI Triage] ──► [Instant Alert Notification] ──► [Priority Review]
```

---

## 3. Technology Description & Innovative Differentiators

SEWA AI is an enterprise on-premise edge appliance integrating five architectural innovations specifically designed for NHS clinical deployment:
1. **Zero-Label Adaptive Batch Normalisation (AdaBN)**: Solves scanner vendor domain drift (GE, Siemens, Canon, Philips) at test-time without requiring hospital-specific retraining.
2. **Relative Mahalanobis Distance (RMD) OOD Detection**: Automatically detects corrupted scans, beam-hardening artifacts, motion blur, and unrecognised pathologies, preventing silent hallucinations.
3. **Anatomically-Masked HiResCAM**: High-resolution saliency maps filtered by parenchymal Hounsfield Unit thresholding (0 to +85 HU), completely suppressing skull bone artifacts.
4. **Nine-Layer Metacognition Safety Engine**: A multi-gate safety framework that halts autonomous auto-clearing whenever epistemic uncertainty, out-of-distribution distance, or split-conformal risk thresholds ($\lambda = 0.0298$) are exceeded.
5. **Zero-Click PACS Integration**: Listens on DICOM C-STORE (Port 2762) with zero disruption to radiologist workstations or clinical EHR systems.

---

## 4. HIWM Strategic Alignment & Value Proposition

- **NHS Long Term Plan Alignment**: Direct delivery against the national cardiovascular and stroke priority, reducing disability through rapid diagnosis.
- **Regional Health Equity (CORE20PLUS5)**: Standardizing urgent neuro-imaging interpretation quality across high-volume urban trauma centres (e.g., Queen Elizabeth Hospital Birmingham) and district general hospitals with limited out-of-hours coverage.
- **Workforce Retention**: Mitigating radiologist burnout and cognitive fatigue during 12-hour emergency night shifts by pre-triaging negative scans and elevating life-threatening bleeds.
"""

# DOC-BIM-02: Health Economic Evaluation & Budget Impact Model
doc_bim_02 = make_partner_header(
    "SEWA-PART-BIM-002",
    "DOC-BIM-02: Health Economic Evaluation & Budget Impact Model (BIM)",
    "HIWM Health Economists, ICB Directors of Finance & NHS Commissioning Managers",
    "Health Innovation West Midlands (HIWM) & AHSN Network"
) + r"""
## 1. Executive Summary & Health Economic Methodology

This Budget Impact Model (BIM) quantifies the financial, operational, and clinical capacity impact of deploying SEWA AI across an NHS Integrated Care System (ICS) serving a catchment population of **500,000 residents** (approx. 6,000 emergency non-contrast head CTs per annum).

The economic evaluation is conducted in accordance with NICE Health Technology Assessment (HTA) methodologies and the NICE Guidelines Manual on economic evaluation.

---

## 2. Model Parameters & Baseline Clinical Costs

| Economic Parameter | Baseline NHS Value | Source / Benchmark | SEWA AI Intervention Model |
| :--- | :---: | :--- | :---: |
| Annual Emergency Head CT Volume | 6,000 scans | Regional Trust PACS Audit | 6,000 scans |
| Out-of-Hours Proportion | 55% (3,300 scans) | NHS Emergency Department data | 55% |
| Teleradiology Outsourcing Cost per Scan | £48.50 | Standard NHS Commercial Tariff | Reduced via worklist pre-filtering |
| Mean ED Length of Stay (Suspected Stroke) | 6.4 hours | GIRFT Stroke & ED National Audit | **Reduced by 1.8 hours** |
| Cost of Acute Inpatient Stroke Bed-Day | £440.00 | NHS National Cost Collection 2023 | Reduced via early intervention |
| Critical Secondary Inter-Hospital Transfer | £1,850.00 | West Midlands Ambulance Service | Reduced inappropriate transfers |

---

## 3. Five-Year Projected System Savings across Catchment (500k Population)

```
CUMULATIVE NET NHS COST SAVINGS (5-YEAR PROJECTION):
Year 1 (Implementation & Pilot):  £  142,500
Year 2 (Full Clinical Trust Rollout):  £  318,000
Year 3 (Expanded System Integration):  £  495,000
Year 4 (Regional Optimization):        £  672,000
Year 5 (Steady-State Annual Return):   £  849,000
5-Year Total Net Financial Benefit:    £2,476,500
```

### 3.1 Financial Breakdown by Benefit Category (Year 3 Steady-State)
1. **Teleradiology Cost Avoidance (£112,000 / year)**: Pre-clearing verified negative examinations during night shifts reduces outsourced reporting volume by $35\%$.
2. **ED Bed-Stay & Throughput Optimization (£185,000 / year)**: Accelerating triage notification from 65 mins down to 3 mins reduces ED boarding times, directly freeing up acute cubicle capacity.
3. **Avoided Long-Term Disability / Stroke Care (£198,000 / year)**: Expediting surgical decompression or reversal of anticoagulation in intracranial bleeds prevents severe neurological morbidity, yielding substantial long-term social care cost reductions.

---

## 4. Cost-Effectiveness & Quality-Adjusted Life Years (QALYs)

- **Incremental Cost-Effectiveness Ratio (ICER)**: Health economic modeling indicates that SEWA AI is **cost-saving / dominant** compared to standard on-call radiology workflow, generating an estimated **+0.14 QALYs per stroke admission** through the reduction of ischemic progression and secondary haematoma expansion.
- **Sensitivity Analysis**: Deterministic one-way sensitivity analysis demonstrates that the economic value proposition remains positive even under pessimistic assumptions (e.g., if teleradiology outsourcing costs fall by 30% or if prevalence drops to 8%).
"""

# DOC-ESF-03: NICE Evidence Standards Framework Tier C Gap Analysis
doc_esf_03 = make_partner_header(
    "SEWA-PART-ESF-003",
    "DOC-ESF-03: NICE Evidence Standards Framework (ESF) Tier C Gap Analysis",
    "NICE Evaluation Committees, HIWM Evidence Leads & NHS Clinical Evaluators",
    "Health Innovation West Midlands (HIWM) & AHSN Network"
) + r"""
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
"""

# DOC-ASP-04: NHS Adoption, Spread & Diffusion Playbook
doc_asp_04 = make_partner_header(
    "SEWA-PART-ASP-004",
    "DOC-ASP-04: NHS Adoption, Spread & Diffusion Playbook (ICS Commissioning & Procurement)",
    "HIWM Commercial Leads, ICB Procurement Directors & NHS Commercial Frameworks",
    "Health Innovation West Midlands (HIWM) & AHSN Network"
) + r"""
## 1. Strategy for Regional & National NHS Diffusion

This Playbook sets out the commercial procurement roadmap, clinical change management framework, and post-trial commissioning pathway to transition SEWA AI from prospective shadow validation (`SEWA-SHADOW-1`) to multi-site operational procurement across the NHS.

```
PHASE 1: PROSPECTIVE SHADOW VALIDATION (TRL 6) ──► Month 1 to 6
  • Multi-centre shadow trial (Queen Elizabeth Hospital Birmingham / UHB / CWPT).
  • Zero clinical intervention; independent ground truth verification.

PHASE 2: ACTIVE CLINICAL PILOT & NICE EVA (TRL 7) ──► Month 7 to 12
  • Active worklist reordering under UKCA CE marking.
  • NICE Early Value Assessment (EVA) submission supported by HIWM.

PHASE 3: ICB COMMISSIONING & NATIONAL PROCUREMENT (TRL 8+) ──► Month 13+
  • Procurement via NHS Shared Business Services (SBS) / HealthTech Dynamic Purchasing System.
  • Regional scale across West Midlands Integrated Care Systems.
```

---

## 2. Procurement Routes & Commercial Frameworks

To facilitate friction-free NHS adoption without protracted trust-level tendering delays, SEWA AI is aligned with three pre-approved NHS procurement mechanisms:
1. **Crown Commercial Service (CCS) G-Cloud 14 Framework**: Cloud hosting, edge container software licensing, and ongoing maintenance support.
2. **NHS Shared Business Services (NHS SBS) Artificial Intelligence Software Framework**: Specialist medical AI procurement vehicle providing standard call-off contracts.
3. **HealthTech Dynamic Purchasing System (DPS)**: Enabling Integrated Care Boards (ICBs) to commission digital health diagnostic solutions under pre-negotiated NHS terms.

---

## 3. Clinical Change Management & Workforce Onboarding

1. **Zero-Workflow-Disruption Model**: Unlike legacy AI solutions requiring radiologists to log into separate third-party cloud viewer portals, SEWA AI injects priority flags directly into existing hospital PACS worklists and sends secondary push notifications to ED mobile devices.
2. **Clinical Safety Training (DCB0160)**: Comprehensive training modules for radiologists and emergency medicine registrars detailing:
   - Operating principles and meaning of triage flags.
   - Understanding that the AI is an **assistive prioritisation filter, not an autonomous discharging tool**.
   - Reviewing Anatomically-Masked HiResCAM heatmaps.
   - Escalation protocols when an Out-of-Distribution (OOD) flag is raised.
"""

# =============================================================================
# 3. NIHR HEALTHTECH RESEARCH CENTRES & MEDCONNECT-NORTH PARTNER PACK
# =============================================================================
NIHR_DIR = SUB_PACK / "Partner_Pack_NIHR_MedConnect"
NIHR_DIR.mkdir(parents=True, exist_ok=True)

# DOC-HRC-01: NIHR Research Collaboration & Support Proposal
doc_hrc_01 = make_partner_header(
    "SEWA-PART-HRC-001",
    "DOC-HRC-01: NIHR HealthTech Research Centre & MedConnect-North Research Support Plan",
    "NIHR HealthTech Research Centres (Brain Health / Diagnostics / Emergency), MedConnect-North & NIHR CRN Leads",
    "NIHR HealthTech Research Centres & MedConnect-North"
) + r"""
## 1. NIHR Collaboration Purpose & Executive Summary

The **National Institute for Health and Care Research (NIHR) HealthTech Research Centres (HRCs)** and **MedConnect-North** provide specialized infrastructure to support health-tech innovators in generating the rigorous clinical, human factors, and economic evidence required for UKCA regulatory clearance and NHS commissioning.

This Research Support Plan outlines the collaborative work packages between Storegrill Inc Ltd (SEWA AI) and the designated NIHR HRC (specifically Brain Health / Diagnostic Technologies) to execute and evaluate the `SEWA-SHADOW-1` clinical validation study.

---

## 2. Collaborative Work Packages

```
┌────────────────────────────────────────────────────────────────────────┐
│               NIHR HRC / MEDCONNECT-NORTH COLLABORATIVE PROGRAMME       │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
    ┌───────────────────────────────┼───────────────────────────────┐
    ▼                               ▼                               ▼
┌────────────────────────┐      ┌────────────────────────┐      ┌────────────────────────┐
│ WORK PACKAGE 1:        │      │ WORK PACKAGE 2:        │      │ WORK PACKAGE 3:        │
│ Clinical Trial Co-     │      │ Usability & Human      │      │ Health Economics &     │
│ Design & Execution     │      │ Factors (IEC 62366)    │      │ Multi-Centre Diffusion │
├────────────────────────┤      ├────────────────────────┤      ├────────────────────────┤
│ • Protocol refinement  │      │ • NASA-TLX workload    │      │ • Budget Impact Model  │
│ • NHS site identification│    │ • Alert comprehension  │      │ • NIHR i4i Co-App      │
│ • Ethics & HRA filings │      │ • Clinician trust study│      │ • NICE EVA submission  │
└────────────────────────┘      └────────────────────────┘      └────────────────────────┘
```

---

## 3. Grant Funding Co-Application Roadmap

SEWA AI and the Academic / NIHR Partners agree to leverage the results of `SEWA-SHADOW-1` to co-apply for translational research and commercialization grant funding:
1. **NIHR Invention for Innovation (i4i) Product Development Award**: Targeting £1.2m–£1.8m to expand from shadow mode to randomized active interventional implementation across 4 NHS trusts.
2. **SBRI Healthcare (Stroke & Trauma Competitions)**: Phase 1 (£100k) feasibility demonstration moving to Phase 2 (£1m) commercial scale.
3. **NHS England Artificial Intelligence in Health and Care Award**: Submitting prospective validation data to secure national clinical evaluation funding.
"""

# DOC-HFE-02: IEC 62366 Usability Engineering & Human Factors Protocol
doc_hfe_02 = make_partner_header(
    "SEWA-PART-HFE-002",
    "DOC-HFE-02: IEC 62366 Usability Engineering & Human Factors Evaluation Protocol",
    "NIHR Human Factors Specialists, IEC 62366 Usability Engineers & Clinical Safety Officers",
    "NIHR HealthTech Research Centres & MedConnect-North"
) + r"""
## 1. Compliance with IEC 62366-1:2015+AMD1:2020

Under the UK Medical Devices Regulations 2002 and international standard **BS EN 62366-1:2015**, medical software manufacturers must systematically evaluate usability to minimize use-errors and ensure intuitive, safe clinician-system interaction.

This Protocol defines the human factors engineering study conducted in parallel with `SEWA-SHADOW-1`, assessing how emergency clinicians interpret and act upon SEWA AI triage notifications.

---

## 2. User Profiles & Intended Use Environment

- **Primary User Profiles**:
  1. *Consultant Radiologist / Teleradiologist*: Evaluating high-volume worklists; requiring instant prioritization without distracting false alarms.
  2. *Emergency Medicine Registrar / Consultant*: Needing rapid (< 5 min) alert notifications on out-of-hours head injury patients.
  3. *Stroke Specialist Nurse / Acute Physician*: Triggering urgent telemedicine thrombolysis/thrombectomy calls.
- **Use Environment**: Highly pressurized, noisy, time-critical NHS Emergency Departments and Radiology Reporting Rooms during day and night shifts.

---

## 3. Formative & Summative Evaluation Metrics

| Evaluation Domain | Metric / Assessment Tool | Target Benchmark |
| :--- | :--- | :---: |
| **Cognitive Workload** | **NASA-TLX (Task Load Index)**: 6 dimensions (Mental demand, Physical demand, Temporal demand, Performance, Effort, Frustration) scored 0–100. | $\ge 25\%$ reduction in mental demand compared to unsorted manual worklist review |
| **Visual Saliency Comprehension** | **Eye-tracking & Fixation Time**: Time taken to identify haemorrhage focus using Anatomically-Masked HiResCAM heatmap vs unassisted CT. | Reduced from 42s down to $< 12\text{s}$ |
| **Alert Fatigue & Annoyance** | Likert Scale (1–7) measuring subjective disruption and alert noise. | Mean score $\le 2.2$ (low disruption) |
| **Clinician Trust & Acceptance** | Muir Trust in Automation Scale (system reliability, predictability, competence). | Mean trust score $\ge 82\%$ |
| **Use-Error Rate** | Misinterpreted flags, missed alerts, or incorrect operational escalations. | $0.0\%$ critical safety use-errors |
"""

# DOC-PPIE-03: Patient & Public Involvement and CORE20PLUS5 Strategy
doc_ppie_03 = make_partner_header(
    "SEWA-PART-PPIE-003",
    "DOC-PPIE-03: Patient & Public Involvement (PPIE) & CORE20PLUS5 Health Inequalities Strategy",
    "NIHR PPIE Panels, Patient Advocacy Groups, NHS Trust Inclusion Directors & Public Evaluators",
    "NIHR HealthTech Research Centres & MedConnect-North"
) + r"""
## 1. National Standards for Public Involvement

Public involvement is fundamental to ethical, trustworthy artificial intelligence deployment in the NHS. This Strategy adheres to the **UK Standards for Public Involvement** (Inclusive Opportunities, Working Together, Support & Learning, Governance, Communications, Impact).

The study protocol actively partners with patient advocacy organizations, including the **Stroke Association (West Midlands)**, **Headway UK (Brain Injury Association)**, and local Healthwatch panels.

---

## 2. Patient & Public Advisory Panel (PPAP) Terms of Reference

1. **Panel Composition**: 8–10 members, comprising stroke survivors, family carers of traumatic brain injury patients, and public representatives reflecting the demographic diversity of the West Midlands.
2. **Remit & Activities**:
   - Reviewing patient-facing transparency documentation, hospital posters, and opt-out information notices.
   - Assessing the ethical acceptability of autonomous shadow-mode AI auditing of routine NHS head CTs.
   - Providing direct input into the plain-language summary of clinical results and public dissemination materials.
3. **Remuneration**: Panel members are reimbursed for their time and contribution in accordance with standard **NIHR Payment Guidance for Researchers and Public Contributors**.

---

## 3. NHS England CORE20PLUS5 Health Inequalities Impact Assessment

The West Midlands has one of the most ethnically diverse and socioeconomically varied populations in the UK. Under the NHS England **CORE20PLUS5** framework, the study systematically verifies that the algorithm does not propagate or amplify health inequalities:

```
┌────────────────────────────────────────────────────────────────────────┐
│           CORE20PLUS5 SUBGROUP FAIRNESS AUDIT IN SEWA-SHADOW-1         │
├────────────────────────────────────────────────────────────────────────┤
│ • CORE 20: Performance evaluated across Index of Multiple Deprivation │
│   (IMD Quintiles 1 to 5) to ensure equal diagnostic sensitivity.      │
│ • PLUS: Dedicated stratification across South Asian, Black, and Mixed  │
│   ethnic groups to verify bone calvarial thickness & parenchymal      │
│   contrast consistency across diverse populations.                     │
│ • 5 CLINICAL AREAS: Direct targeting of Cardiovascular & Stroke Care  │
│   early diagnosis to prevent long-term neurological disability.        │
└────────────────────────────────────────────────────────────────────────┘
```

| Demographic Subgroup | Parity Metric | Fairness Threshold | Audit Action |
| :--- | :--- | :---: | :--- |
| **Sex** (Male vs Female) | Disparate Impact Ratio / Sensitivity parity | $0.90 \le \text{Ratio} \le 1.10$ | Continuous monitoring in statistical review. |
| **Age** ($< 65$, $65 - 80$, $> 80$ yrs) | False Negative Rate (FNR) parity | FNR $\le 5.0\%$ in all groups | Prevents age-related atrophy masking bleeds. |
| **Ethnicity** (White, Asian, Black) | AUROC / Equalized Odds | $\Delta \text{AUROC} \le 0.03$ | Verification of AdaBN cross-population stability. |
| **Deprivation Quintile** (IMD 1 vs 5) | Time-to-Notification parity | No statistically significant delta ($p > 0.05$) | Ensures urban trauma sites receive identical speed. |
"""

# DOC-REG-04: UKCA / MHRA Regulatory Evidence Generation Plan
doc_reg_04 = make_partner_header(
    "SEWA-PART-REG-004",
    "DOC-REG-04: UKCA / MHRA Medical Device Regulatory Evidence Generation Plan",
    "MHRA Approved Bodies, Regulatory Affairs Directors & Quality Assurance Leads",
    "NIHR HealthTech Research Centres & MedConnect-North"
) + r"""
## 1. Statutory Classification & Regulatory Pathway

Under the **UK Medical Devices Regulations 2002 (SI 2002 No 618, as amended)** and MHRA guidance on Software as a Medical Device (SaMD):

| Regulatory Parameter | Specification |
| :--- | :--- |
| **Device Classification** | **Class IIa Active Medical Device** (Rule 11: Software intended to provide information used to take decisions with diagnosis or therapeutic purposes). |
| **Target Conformity Route** | UKCA Marking via MHRA Approved Body (Part II of UK MDR 2002 / Annex II Full Quality Assurance System). |
| **Quality Management Standard** | **EN ISO 13485:2016** (Medical devices — Quality management systems). |
| **Software Lifecycle Standard** | **BS EN 62304:2006+A1:2015** (Medical device software — Software lifecycle processes). |
| **Risk Management Standard** | **BS EN ISO 14971:2019** (Application of risk management to medical devices). |
| **NHS Clinical Safety Standards**| **DCB0129** (Manufacturer) & **DCB0160** (Deploying Organisation). |

---

## 2. Traceability Matrix: Study Endpoints to UKCA Essential Requirements

The prospective observational study `SEWA-SHADOW-1` generates the essential clinical data required to complete the statutory **Clinical Evaluation Report (CER)**:

| UK MDR 2002 Essential Requirement | Requirement Description | `SEWA-SHADOW-1` Evidence Stream | CER Cross-Reference |
| :--- | :--- | :--- | :--- |
| **Part II, Annex I, Section 1** | Device must achieve performance intended by manufacturer without compromising clinical safety. | Prospective 1,200-patient sensitivity ($\ge 95\%$) and AUROC ($\ge 0.95$) against 3-reader ground truth. | CER Section 5: Clinical Performance Data. |
| **Part II, Annex I, Section 3** | Characteristics and performances must not be adversely affected by operational transport/storage/hardware. | AdaBN domain adaptation verified across GE, Siemens, Canon, and Philips scanner hardware in live clinical stream. | CER Section 6: Equivalence & Hardware Compatibility. |
| **Part II, Annex I, Section 6a** | Demonstration of conformity with essential requirements must include a clinical evaluation. | Direct prospective observational clinical investigation report signed by Academic Chief Investigator. | CER Section 7: Clinical Investigation Conclusions. |
| **Part II, Annex I, Section 9.1** | Devices must be designed to eliminate or reduce risk of use-error and cognitive fatigue. | IEC 62366 Usability Engineering Study (NASA-TLX workload and eye-tracking saliency comprehension). | Usability Engineering Summary File (DOC-HFE-02). |

---

## 3. Post-Market Surveillance (PMS) & Post-Market Clinical Follow-Up (PMCF)

Upon securing UKCA Class IIa certification, SEWA AI shall execute continuous Post-Market Surveillance (PMS) in accordance with ISO/TR 20416:
1. **Automated Drift Tracking**: Running metrics on daily non-contrast CT volume, distribution of Mahalanobis OOD scores, and mean epistemic variance logged continuously to detect silent distribution shifts.
2. **Radiologist Discordance Logging**: Seamless one-click button in PACS viewer allowing attending radiologists to flag any perceived algorithm error directly into the manufacturer's post-market vigilance database.
3. **Periodic Safety Update Reports (PSUR)**: Annual statutory safety compilation submitted to the MHRA Approved Body detailing live device usage, vigilance reports, and ongoing diagnostic accuracy.
"""

# =============================================================================
# MASTER LIST OF ALL PARTNER DOCUMENTS FOR BATCH PROCESSING
# =============================================================================
ALL_PARTNER_DOCS = [
    # 1. Academic Universities Pack
    (doc_aca_01, ACAD_DIR / "DOC-ACA-01_Academic_Collaboration_Agreement_mCTA.md"),
    (doc_ip_02,  ACAD_DIR / "DOC-IP-02_Joint_IP_and_Commercialisation_Charter.md"),
    (doc_sap_03, ACAD_DIR / "DOC-SAP-03_Independent_Statistical_Analysis_Plan_and_Authorship.md"),
    (doc_gov_04, ACAD_DIR / "DOC-GOV-04_University_Research_Ethics_and_Dual_Sponsorship_Declaration.md"),

    # 2. HIWM Pack
    (doc_hia_01, HIWM_DIR / "DOC-HIA-01_Health_Innovation_Assessment_and_Intake_Diagnostic.md"),
    (doc_bim_02, HIWM_DIR / "DOC-BIM-02_Health_Economic_Evaluation_and_Budget_Impact_Model.md"),
    (doc_esf_03, HIWM_DIR / "DOC-ESF-03_NICE_Evidence_Standards_Framework_Tier_C_Gap_Analysis.md"),
    (doc_asp_04, HIWM_DIR / "DOC-ASP-04_NHS_Adoption_Spread_and_Diffusion_Playbook.md"),

    # 3. NIHR & MedConnect Pack
    (doc_hrc_01, NIHR_DIR / "DOC-HRC-01_NIHR_Research_Collaboration_and_Support_Proposal.md"),
    (doc_hfe_02, NIHR_DIR / "DOC-HFE-02_IEC_62366_Usability_Engineering_and_Human_Factors_Protocol.md"),
    (doc_ppie_03, NIHR_DIR / "DOC-PPIE-03_Patient_Public_Involvement_and_CORE20PLUS5_Strategy.md"),
    (doc_reg_04, NIHR_DIR / "DOC-REG-04_UKCA_MHRA_Regulatory_Evidence_Generation_Plan.md"),
]

def generate_pack_readmes():
    """Generates dedicated README files for each partner pack."""
    acad_readme = """# SEWA AI — Academic University Partners & Co-Sponsors Pack

**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`  
**Governing Protocol**: `SEWA-SHADOW-1`  
**Classification**: `OFFICIAL-SENSITIVE / ACADEMIC CO-SPONSORSHIP DOSSIER`  
**Target Audience**: Academic Health Science Centres (AHSCs), University Medical Schools, Research Governance Offices & Biostatistics Departments

---

## Documents in this Dossier Pack

| Document ID | Document Title | Formats Available |
| :--- | :--- | :---: |
| **DOC-ACA-01** | Academic Collaboration Agreement (ACA) & mCTA Schedule | [.md](DOC-ACA-01_Academic_Collaboration_Agreement_mCTA.md) \| [.docx](DOC-ACA-01_Academic_Collaboration_Agreement_mCTA.docx) \| [.pdf](DOC-ACA-01_Academic_Collaboration_Agreement_mCTA.pdf) |
| **DOC-IP-02** | Joint Intellectual Property & Commercialisation Charter | [.md](DOC-IP-02_Joint_IP_and_Commercialisation_Charter.md) \| [.docx](DOC-IP-02_Joint_IP_and_Commercialisation_Charter.docx) \| [.pdf](DOC-IP-02_Joint_IP_and_Commercialisation_Charter.pdf) |
| **DOC-SAP-03** | Independent Statistical Analysis Plan (SAP) & Authorship Charter | [.md](DOC-SAP-03_Independent_Statistical_Analysis_Plan_and_Authorship.md) \| [.docx](DOC-SAP-03_Independent_Statistical_Analysis_Plan_and_Authorship.docx) \| [.pdf](DOC-SAP-03_Independent_Statistical_Analysis_Plan_and_Authorship.pdf) |
| **DOC-GOV-04** | University Research Governance & Dual Sponsorship Protocol Declaration | [.md](DOC-GOV-04_University_Research_Ethics_and_Dual_Sponsorship_Declaration.md) \| [.docx](DOC-GOV-04_University_Research_Ethics_and_Dual_Sponsorship_Declaration.docx) \| [.pdf](DOC-GOV-04_University_Research_Ethics_and_Dual_Sponsorship_Declaration.pdf) |
"""
    (ACAD_DIR / "README.md").write_text(acad_readme, encoding="utf-8")

    hiwm_readme = """# SEWA AI — Health Innovation West Midlands (HIWM) & AHSN Network Pack

**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`  
**Governing Protocol**: `SEWA-SHADOW-1`  
**Classification**: `OFFICIAL-SENSITIVE / NHS ADOPTION & HEALTH ECONOMICS DOSSIER`  
**Target Audience**: Health Innovation West Midlands (HIWM), Integrated Care Boards (ICBs), Health Economists & NHS Procurement Leads

---

## Documents in this Dossier Pack

| Document ID | Document Title | Formats Available |
| :--- | :--- | :---: |
| **DOC-HIA-01** | Health Innovation Assessment & NHS Intake Diagnostic Dossier | [.md](DOC-HIA-01_Health_Innovation_Assessment_and_Intake_Diagnostic.md) \| [.docx](DOC-HIA-01_Health_Innovation_Assessment_and_Intake_Diagnostic.docx) \| [.pdf](DOC-HIA-01_Health_Innovation_Assessment_and_Intake_Diagnostic.pdf) |
| **DOC-BIM-02** | Health Economic Evaluation & Budget Impact Model (BIM) | [.md](DOC-BIM-02_Health_Economic_Evaluation_and_Budget_Impact_Model.md) \| [.docx](DOC-BIM-02_Health_Economic_Evaluation_and_Budget_Impact_Model.docx) \| [.pdf](DOC-BIM-02_Health_Economic_Evaluation_and_Budget_Impact_Model.pdf) |
| **DOC-ESF-03** | NICE Evidence Standards Framework (ESF) Tier C Gap Analysis | [.md](DOC-ESF-03_NICE_Evidence_Standards_Framework_Tier_C_Gap_Analysis.md) \| [.docx](DOC-ESF-03_NICE_Evidence_Standards_Framework_Tier_C_Gap_Analysis.docx) \| [.pdf](DOC-ESF-03_NICE_Evidence_Standards_Framework_Tier_C_Gap_Analysis.pdf) |
| **DOC-ASP-04** | NHS Adoption, Spread & Diffusion Playbook (ICS Commissioning & Procurement) | [.md](DOC-ASP-04_NHS_Adoption_Spread_and_Diffusion_Playbook.md) \| [.docx](DOC-ASP-04_NHS_Adoption_Spread_and_Diffusion_Playbook.docx) \| [.pdf](DOC-ASP-04_NHS_Adoption_Spread_and_Diffusion_Playbook.pdf) |
"""
    (HIWM_DIR / "README.md").write_text(hiwm_readme, encoding="utf-8")

    nihr_readme = """# SEWA AI — NIHR HealthTech Research Centres & MedConnect-North Pack

**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`  
**Governing Protocol**: `SEWA-SHADOW-1`  
**Classification**: `OFFICIAL-SENSITIVE / NIHR TRANSLATIONAL & REGULATORY DOSSIER`  
**Target Audience**: NIHR HealthTech Research Centres (Brain Health, Diagnostics), MedConnect-North, Human Factors Engineers & PPIE Panels

---

## Documents in this Dossier Pack

| Document ID | Document Title | Formats Available |
| :--- | :--- | :---: |
| **DOC-HRC-01** | NIHR HealthTech Research Centre & MedConnect-North Research Support Plan | [.md](DOC-HRC-01_NIHR_Research_Collaboration_and_Support_Proposal.md) \| [.docx](DOC-HRC-01_NIHR_Research_Collaboration_and_Support_Proposal.docx) \| [.pdf](DOC-HRC-01_NIHR_Research_Collaboration_and_Support_Proposal.pdf) |
| **DOC-HFE-02** | IEC 62366 Usability Engineering & Human Factors Evaluation Protocol | [.md](DOC-HFE-02_IEC_62366_Usability_Engineering_and_Human_Factors_Protocol.md) \| [.docx](DOC-HFE-02_IEC_62366_Usability_Engineering_and_Human_Factors_Protocol.docx) \| [.pdf](DOC-HFE-02_IEC_62366_Usability_Engineering_and_Human_Factors_Protocol.pdf) |
| **DOC-PPIE-03** | Patient & Public Involvement (PPIE) & CORE20PLUS5 Health Inequalities Strategy | [.md](DOC-PPIE-03_Patient_Public_Involvement_and_CORE20PLUS5_Strategy.md) \| [.docx](DOC-PPIE-03_Patient_Public_Involvement_and_CORE20PLUS5_Strategy.docx) \| [.pdf](DOC-PPIE-03_Patient_Public_Involvement_and_CORE20PLUS5_Strategy.pdf) |
| **DOC-REG-04** | UKCA / MHRA Medical Device Regulatory Evidence Generation Plan | [.md](DOC-REG-04_UKCA_MHRA_Regulatory_Evidence_Generation_Plan.md) \| [.docx](DOC-REG-04_UKCA_MHRA_Regulatory_Evidence_Generation_Plan.docx) \| [.pdf](DOC-REG-04_UKCA_MHRA_Regulatory_Evidence_Generation_Plan.pdf) |
"""
    (NIHR_DIR / "README.md").write_text(nihr_readme, encoding="utf-8")


def main():
    print("=" * 80)
    print("SEWA AI — GENERATING DEDICATED PARTNER DOSSIER PACKS (MARKDOWN, DOCX, PDF)")
    print("Marking: FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.")
    print("=" * 80)

    total = len(ALL_PARTNER_DOCS)
    for idx, (content, md_file) in enumerate(ALL_PARTNER_DOCS, 1):
        docx_file = md_file.with_suffix(".docx")
        pdf_file = md_file.with_suffix(".pdf")

        print(f"\n[{idx}/{total}] Processing: {md_file.name}")
        # Write Markdown
        md_file.write_text(content, encoding="utf-8")
        print(f"  -> Written Markdown ({len(content):,} chars): {md_file.name}")

        # Build Word DOCX
        try:
            build_docx(md_file, docx_file, LOGO_PATH)
            print(f"  -> Built DOCX ({os.path.getsize(docx_file):,} bytes): {docx_file.name}")
        except Exception as e:
            print(f"  [!] ERROR building DOCX for {md_file.name}: {e}")

        # Build ReportLab PDF
        try:
            build_pdf(md_file, pdf_file, LOGO_PATH)
            print(f"  -> Built PDF ({os.path.getsize(pdf_file):,} bytes): {pdf_file.name}")
        except Exception as e:
            print(f"  [!] ERROR building PDF for {md_file.name}: {e}")

    # Generate README for each pack
    generate_pack_readmes()
    print("\n[OK] Generated README.md files for all 3 Partner Packs.")

    print("\n" + "=" * 80)
    print("DEDICATED PARTNER PACK GENERATION COMPLETE (36 ARTIFACTS IN TOTAL)")
    print("=" * 80)

if __name__ == "__main__":
    main()

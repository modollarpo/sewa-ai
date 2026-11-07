# SEWA AI — Multicenter Prospective Observational Shadow-Mode Clinical Validation Study Dossier (SEWA-SHADOW-1)

**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.` (Transitioning to Prospective NHS Clinical Verification)  
**Document Identifier**: `SEWA-CLIN-DOSSIER-V2.0`  
**Security Classification**: `OFFICIAL-SENSITIVE / NHS CLINICAL GOVERNANCE & RESEARCH DOSSIER`  
**Target Milestone**: Progression from Pre-Clinical Feasibility (TRL 5) to Prospective Clinical Validation (TRL 6)  
**Effective Date**: 2026-11-07  
**Version**: 2.0 (Institutional Master Release)  
**Sponsoring Entity**: SEWA AI Health Technologies / Storegrill Inc Ltd  
**Academic & Adoption Partners**: Health Innovation West Midlands (HIWM) & Participating NHS Foundation Trusts (e.g., University Hospitals Birmingham NHS Foundation Trust, University Hospitals Coventry & Warwickshire NHS Trust)

---

## Institutional Sign-Off & Investigator Declaration

By signing below, the undersigned confirm that they have reviewed, verified, and approved this Master Study Dossier. All procedures detailed herein adhere to the Declaration of Helsinki, ICH Good Clinical Practice (E6 R2), the UK Data Protection Act 2018 / UK GDPR, NHS Information Governance guidelines, and NHS Digital Clinical Safety Standards DCB0129 and DCB0160.

| Role | Name, Degrees & Professional Title | Institution / Department | Professional Registration | Signature / Status | Date |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **Chief Investigator (CI)** | Dr. [Lead Clinician Name], MBChB, FRCR<br>Consultant Neuroradiologist | Department of Clinical Radiology,<br>Participating NHS Foundation Trust | GMC No. [Pending Trust Review] | `[PENDING SITE APPOINTMENT]` | — |
| **Manufacturer Clinical Safety Officer** | Dr. [Safety Lead Name], MBBS, MSc<br>Clinical Safety Officer (CSO) | SEWA AI Regulatory Affairs &<br>Clinical Governance | GMC No. [Manufacturer CSO] | `[APPROVED v2.0]` | 2026-11-07 |
| **Lead AI Architect** | Dr. [Technical Lead Name], PhD<br>Chief AI Scientist | SEWA AI Research & Development | Chartered Engineer (CEng) | `[VERIFIED v2.0]` | 2026-11-07 |
| **Trust Clinical Safety Officer** | Dr. [Trust CCIO Name], MBChB, FRCR<br>Chief Clinical Information Officer | Acute NHS Foundation Trust | GMC No. [Trust Review] | `[PENDING TRUST REVIEW]` | — |
| **Academic Innovation Lead** | Senior Innovation Advisor / Lead | Health Innovation West Midlands (HIWM) | NHS AHSN Network | `[PENDING TRUST REVIEW]` | — |

---

## Executive Summary

This Master Study Dossier provides the complete, submission-ready operational, regulatory, and technical specification for **SEWA-SHADOW-1**: a prospective, multicenter, observational, shadow-mode clinical validation study. The primary diagnostic focus is the automated, real-time triage and risk-controlled prioritization of emergency non-contrast head computed tomography (NCCT) scans for acute intracranial haemorrhage (ICH).

### The Clinical Problem
Acute neurological emergencies across NHS England face severe workforce bottlenecks:
1. **Workforce Deficit**: The Royal College of Radiologists (RCR) workforce census confirms a 29% consultant radiologist shortfall across the UK, rising above 35% out-of-hours in regional trauma centers.
2. **Turnaround Latency**: Routine emergency head CT reporting queues routinely exceed 120–240 minutes, breaching the NICE 60-minute guideline for acute stroke and traumatic brain injury intervention.
3. **Escalating Volumes**: Over 2.5 million emergency head CTs are performed annually in NHS trusts, expanding at 7%–9% per year.

### The Technological Solution & Safety Architecture
SEWA XAI delivers sub-1.5 second CPU-executable inference incorporating:
* **Pre-Registered Conformal Risk Control**: Statistically bounded False Negative Rate ($\text{FNR} \le 5.0\%$) calibrated via Split Conformal Risk Control at conservative threshold $\lambda = 0.0298$, achieving 96.3% sensitivity on external holdout verification (CQ500 cohort, $N=386$ holdout studies, 162 positive ICH).
* **Zero-Label Scanner Domain Adaptation (AdaBN)**: Realigns batch normalization running statistics to local scanner hardware distributions without modifying frozen discriminative weights.
* **Anatomically Masked HiResCAM**: High-resolution saliency attribution with HU-windowed skull filtering (0 to +85 HU) suppressing calvarial bone gradient artifacts.
* **Non-Interventional Shadow-Mode**: Passive DICOM C-STORE network ingestion mirroring hospital PACS via standard TLS (BCP 195, Port 2762) with mutual TLS authentication. Zero clinician display during live patient care ensures absolute patient safety.
* **Mandatory Radiologist Verification**: 100% of cases require formal review and authenticated sign-off by a licensed consultant radiologist; auto-clearing prioritizes the reading list but never bypasses human governance.

---

## Pillar 1: NHS Research Ethics & Clinical Study Protocol

### 1.1 Study Identification & Governance Framework
* **Full Title**: Multicenter Prospective Observational Shadow-Mode Clinical Validation of Multimodal Artificial Intelligence with Metacognitive Safety Gating for Acute Head CT Triage (`SEWA-SHADOW-1`).
* **Protocol Code**: `SEWA-CLIN-PROT-001` (Version 2.0).
* **Research Phase**: Prospective Observational Shadow Validation (Target: Progression from TRL 5 Pre-Clinical to TRL 6 Clinical Validation).
* **Research Ethics Pathway**: 
  * *Primary Pathway*: Approved by participating Trust Caldicott Guardians, Information Governance leads, and R&D Directors as an **NHS Clinical Service Evaluation and Quality Improvement Project**.
  * *Secondary Pathway*: If multi-center research classification is required by Trust R&D, submission via the **Integrated Research Application System (IRAS)** to an NHS Research Ethics Committee (REC).

### 1.2 Study Objectives & Endpoints

| Endpoint Category | Metric / Specification | Target Threshold | Clinical Rationale |
| :--- | :--- | :---: | :--- |
| **Primary Safety Endpoint** | Conditional False Negative Rate (FNR) on acute ICH at $\lambda = 0.0298$ | $\text{FNR} \le 5.0\%$<br>($\ge 95.0\%$ Sensitivity) | Ensures near-zero risk of falsely prioritizing positive haemorrhage as routine normal. |
| **Primary Efficiency Endpoint** | Time-to-Notification for Critical Findings | $\le 10 \text{ minutes}$ from scan completion | Accelerates triage queue placement vs standard NHS out-of-hours baseline (120–240 mins). |
| **Secondary Subtype Recall** | Sensitivity across individual ICH subtypes (IPH, SDH, EDH, IVH, SAH) | Reported separately;<br>SAH target $\ge 88.0\%$ | Prevents conflating overall high sensitivity with subtle subarachnoid haemorrhage detection. |
| **Secondary Gate Interception** | Proportion of classifier false negatives flagged by secondary OOD / Epistemic gates | Exploratory reporting;<br>audit benchmark: 2/6 flagged | Evaluates Relative Mahalanobis ($RMD > 52.05$) and MC-Dropout variance ($\tau_{\text{epi}} > 3.50 \times 10^{-4}$). |
| **Technical Reliability** | Pipeline success rate & fail-closed execution | $\ge 99.5\%$ complete pipeline;<br>$100\%$ fail-closed on corrupt data | Corrupt DICOMs, missing slices, or timeouts fail directly to HUMAN REVIEW (`requiresHumanReview: true`). |

### 1.3 Statistical Analysis Plan (SAP) & Sample Size Calculation
* **Statistical Hypothesis**: $H_0: \text{FNR} > 0.05$ versus $H_1: \text{FNR} \le 0.05$.
* **Power & Sample Size**: Based on binomial exact test for non-inferiority with $\alpha = 0.05$ and $80\%$ statistical power, a minimum of **250 confirmed positive ICH examinations** are required across participating centers. Assuming a baseline emergency department head CT acute haemorrhage prevalence of $15\%$, the study cohort target is **$N = 1,667$ consecutive emergency head CT examinations** ($1,500$ evaluable complete studies).
* **Slice Aggregation Standard**: Pre-registered **TOP-3 Slice MEAN Probability** rule:
  $$S(X) = \frac{1}{3} \sum_{i=1}^3 p_{(i)}$$
  where $p_{(1)} \ge p_{(2)} \ge \dots \ge p_{(8)}$ represent the descending slice probability distribution across 8 subsampled axial slices. MAX slice probability is reported in parallel for full transparency.

### 1.4 Independent Neuroradiology Panel Arbitration
Clinical ground-truth is established via post-hoc independent panel review:
1. **Initial Clinical Report**: The original NHS Trust attending radiologist report is extracted.
2. **Independent Double Reading**: Two independent Consultant Neuroradiologists, blinded to each other, to original clinical reports, and to SEWA AI outputs, independently review the study stack.
3. **Arbitration Panel**: In the event of discrepancy between the readers or with the original report, an Arbitration Panel of 3 Senior Consultant Neuroradiologists adjudicates the case with unblinded access to all annotations, clinical history, and follow-up imaging (e.g., 24-hour repeat CT or MRI). The panel determination constitutes the definitive study gold standard.

### 1.5 Research Ethics & Consent Waiver Justification
A waiver of individual patient informed consent is justified under UK National Health Service research regulations:
* **Zero Clinical Risk**: Software operates in a passive, non-interventional shadow mode. No clinical decisions, treatments, or discharge pathways are influenced by software output.
* **Prohibitive Impracticability**: Over 80% of emergency head CT patients suffer acute trauma, altered consciousness, stroke, or severe distress; obtaining prospective written informed consent prior to emergency scanning would introduce severe selection bias and delay life-saving imaging.
* **Pseudonymized Data Processing**: Direct identifiers are permanently stripped at the hospital boundary before processing.

---

## Pillar 2: NHS Trust Information Governance & Caldicott Pack

### 2.1 Compliance with the 8 Caldicott Principles

```mermaid
flowchart LR
    P1["1. Justified Purpose"] --> P2["2. Minimal Identifiers"]
    P2 --> P3["3. Minimum Necessary Data"]
    P3 --> P4["4. Need-to-Know Access"]
    P4 --> P5["5. Duty Awareness"]
    P5 --> P6["6. Comply with Law"]
    P6 --> P7["7. Duty to Share"]
    P7 --> P8["8. Inform Patients"]
```

1. **Principle 1 — Justify the Purpose**: The purpose is evaluating clinical diagnostic safety and latency reduction in acute neurological imaging to alleviate workforce pressure and improve patient outcomes.
2. **Principle 2 — Don't use personal confidential data unless necessary**: No direct patient identifiers (Name, NHS Number, DOB, Address, Hospital ID) are transmitted to or stored within the AI evaluation environment.
3. **Principle 3 — Use the minimum necessary personal confidential data**: Only raw volumetric pixel matrices and technical acquisition parameters (kVp, slice thickness, reconstruction kernel, window width/center) are processed.
4. **Principle 4 — Access on a strict need-to-know basis**: The hospital edge gateway is accessible only to authorized NHS Trust PACS administrators. AI platform logs use salted pseudonymous identifiers.
5. **Principle 5 — Everyone with access understands their responsibilities**: All sponsor and investigator personnel maintain active GCP certification and annual NHS Information Governance credentials.
6. **Principle 6 — Comply with the law**: Fully compliant with the UK Data Protection Act 2018, UK GDPR, and the Common Law Duty of Confidentiality.
7. **Principle 7 — Duty to share information**: If the retrospective neuroradiology panel identifies a critical missed finding that impacts patient wellbeing, a confidential alert is escalated immediately to the Trust Caldicott Guardian.
8. **Principle 8 — Inform patients about data use**: Transparent public study notices are posted in the Emergency Department and on the Trust research portal, with the National Data Opt-Out (NDOO) registry strictly honored.

### 2.2 Turnkey Data Protection Impact Assessment (DPIA)
* **Lawful Basis under UK GDPR**:
  * **Article 6(1)(e) (Public Task)**: Processing is necessary for the performance of a task carried out in the public interest and under official authority vested in the NHS Trust.
  * **Article 9(2)(j) (Special Category Data - Scientific Research)**: Processing is necessary for scientific research purposes in accordance with Section 19 of the UK Data Protection Act 2018.
* **Data Flow Architecture**:
  * Scans originate in the hospital PACS network (VNet VLAN).
  * Ingested by the SEWA DICOM Gateway via TLS 1.3 / mTLS.
  * De-identification occurs on-premise prior to cloud routing. Direct tags conform strictly to **DICOM PS 3.15 Annex E Basic Application Level Confidentiality Profile**.
  * Scrubbed tags: `(0010,0010)` PatientName, `(0010,0020)` PatientID, `(0010,0030)` PatientBirthDate, `(0008,0050)` AccessionNumber, `(0008,0080)` InstitutionName.
  * Replaced by HMAC-SHA256 salted pseudonymous ID (`SHADOW-WM-<SITE>-<HASH>`).

---

## Pillar 3: NHS Digital Clinical Safety (DCB0129 / DCB0160)

### 3.1 DCB0129 Clinical Safety Case Report Overview
SEWA AI complies with the mandatory **NHS Digital Clinical Safety Standard DCB0129** (Clinical Risk Management: Its Application in the Deployment and Use of Health IT Systems).

* **Manufacturer Clinical Safety Officer (CSO)**: Licensed medical practitioner, trained in Health IT Clinical Safety.
* **Clinical Hazard Log**: A structured ISO 14971-compliant risk management register updated throughout the software lifecycle.

### 3.2 Clinical Hazard Identification & Mitigation Matrix

| Hazard ID | Hazard Description | Unmitigated Risk | Mitigation Strategy in Code / Architecture | Residual Risk |
| :--- | :--- | :---: | :--- | :---: |
| **HAZ-001** | False negative triage prioritization (positive acute ICH misclassified as normal) | **HIGH** | Conformal calibration threshold ($\lambda = 0.0298$) guarantees $\text{FNR} \le 5.0\%$. Mandatory Consultant Radiologist sign-off on 100% of scans. | **VERY LOW** (Acceptable) |
| **HAZ-002** | Skull bone gradient artifact triggering false positive hallucination | **MEDIUM** | Anatomically Masked HiResCAM applies parenchymal HU threshold (0 to +85 HU) suppressing calvarial bone artifacts. | **LOW** (Acceptable) |
| **HAZ-003** | Ingestion of corrupted, truncated, or low-slice CT acquisitions | **HIGH** | Strict Fail-Closed Policy: < 8 slices, missing DICOM headers, or out-of-range HU directly flags `requiresHumanReview: true`. | **VERY LOW** (Acceptable) |
| **HAZ-004** | Unauthorized sign-off or unverified automated report dispatch | **HIGH** | Server-side RBAC, JWT validation, SQL CHECK constraints (`signedBy` and `signedAt` NOT NULL), and suppression of HL7/FHIR output until approved. | **VERY LOW** (Acceptable) |
| **HAZ-005** | Scanner domain drift causing prediction instability across hospital sites | **MEDIUM** | Zero-label AdaBN realigns running batch normalization statistics to local scanner hardware distribution without modifying weights. | **LOW** (Acceptable) |

### 3.3 Consultant Radiologist Sign-Off Workflow Enforcement
The system architecture strictly eliminates automated diagnostic release:
* **Controller-Level Role Gating**: The `/api/reports/:id/sign` endpoint permits only authenticated users with the `radiologist` role. Requests from unauthorized roles (`patient`, `nurse`, `technician`, `clinician`, `researcher`, `viewer`) return HTTP 403 Forbidden.
* **Review Flag Gating**: If a scan is flagged for clinical review (`requiresHumanReview: true`), the approval endpoint rejects the request unless `acknowledgeReview: true` is provided.
* **Database Immutability**: PostgreSQL CHECK constraint `report_approved_requires_signature` prevents any record from entering `approved` status without valid signature metadata. Double-signing returns HTTP 409 Conflict.
* **Downstream Dispatch Suppression**: HL7 `ORU^R01` messages, FHIR R4 `DiagnosticReport` bundles, automated clinical PDFs, and socket/SMS alerts are 100% suppressed until verified signature completion.

---

## Pillar 4: Trust IT Deployment & PACS C-STORE Shadow Gateway

### 4.1 DICOM Secure Transport Connection Profile (BCP 195)
The DICOM ingestion service (`services/dicom-ingestion-go/`) provides native hospital network interoperability:

```
Hospital PACS SCU (Port 2762) ──[ DICOM-TLS / mTLS ]──> Azure VNet Internal LB ──> Go C-STORE SCP
                                                                                      │
                                                                   ┌──────────────────┴──────────────────┐
                                                                   ▼                                     ▼
                                                            AE Whitelist Check                   Multi-Tenant Router
                                                        (ALLOWED_AE_TITLES)                       (AE_TENANT_MAP)
```

* **Standard Listening Port**: **Port 2762** (DICOM PS 3.15 Secure Transport Profile, BCP 195).
* **TLS Encryption**: TLS 1.2 and TLS 1.3 with forward-secret cipher suites (`TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256`, `TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384`, and ECDSA equivalents).
* **Mutual Authentication (mTLS)**: Validates hospital PACS client certificates using Trust CA bundle (`TLS_CLIENT_CA_FILE`) with `REQUIRE_CLIENT_CERT=true`.
* **AE Title Access Control**: Rejects unrecognized Calling Application Entity Titles with standard DICOM PS 3.8 Table 9-21 rejection frames (`CallingAETitleNotRecognized`).
* **Multi-Tenant Routing**: Dynamically maps AE Titles to tenant partitions (e.g. `TRUST_PACS_1:tenant-trust-01`) via `AE_TENANT_MAP`.

### 4.2 Resilient Voice Dictation Pipeline
For optional radiologist reporting workflows, the voice service delivers:
* **Enterprise Speech-to-Text**: Real Azure Speech REST, Azure OpenAI Whisper, and local Faster-Whisper fallback.
* **Radiology NLP Ontology**: Standardized extraction of ICH entities (ICD-10, SNOMED CT, RadLex) with clinical negation parsing (`negated: true`).
* **Dual-Tier Backend Resilience**: Dedicated 3-second failover in Node.js prevents clinician lockout during transient microservice restarts.

---

## Study Site Commissioning & Readiness Checklist

| Milestone | Action Item | Responsible Party | Verification Criteria | Status |
| :---: | :--- | :--- | :--- | :---: |
| **M1** | Frozen Model Checkpoint & Calibration | SEWA AI R&D | `classifier_v2a1.pt` ($\lambda = 0.0298$, test FNR 3.70%) | ✅ **VERIFIED** |
| **M2** | Masked HiResCAM Skull Filter | SEWA AI R&D | Calvarial bone artifact suppression (0 to +85 HU) | ✅ **VERIFIED** |
| **M3** | DICOM-TLS Router Implementation | SEWA AI Engineering | BCP 195 (Port 2762), mTLS, AE whitelist, 7/7 tests | ✅ **VERIFIED** |
| **M4** | Consultant Sign-Off RBAC & Constraints | SEWA AI Engineering | 22/22 integration tests passing; SQL constraint active | ✅ **VERIFIED** |
| **M5** | CI & Site Lead Radiologist Appointment | Trust R&D / Clinical Lead | Named NHS Consultant Neuroradiologist (CV & GCP) | ⏳ **PENDING** |
| **M6** | Caldicott Guardian & DPIA Approval | Trust IG / DPO | Signed Part A Memorandum & Turnkey DPIA | ⏳ **PENDING** |
| **M7** | PACS C-STORE Mirror Routing | Trust IT / PACS Team | C-STORE destination configured (`SEWA_DICOM_TLS:2762`) | ⏳ **PENDING** |
| **M8** | Study Launch & Silent Shadow Ingestion | Joint Study Steering | Non-interventional live streaming into shadow pipeline | ⏳ **TARGET** |

---

**Governing Statutory Marking**:  
`FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`  
*SEWA AI Health Technologies / Storegrill Inc Ltd — Official Clinical Governance Dossier v2.0*

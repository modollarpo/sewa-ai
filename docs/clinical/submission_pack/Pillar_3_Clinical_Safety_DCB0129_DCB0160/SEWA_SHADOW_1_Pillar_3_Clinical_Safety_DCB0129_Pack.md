# SEWA AI — Clinical Validation Study Submission Dossier (SEWA-SHADOW-1)
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`
**Security Classification**: `OFFICIAL-SENSITIVE / NHS CLINICAL GOVERNANCE & RESEARCH DOSSIER`
**Sponsor**: SEWA AI Health Technologies / Storegrill Inc Ltd
**Effective Date**: 2026-11-07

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

---
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`

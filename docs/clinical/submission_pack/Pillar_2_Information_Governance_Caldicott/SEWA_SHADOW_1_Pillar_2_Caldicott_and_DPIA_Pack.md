# SEWA AI — Clinical Validation Study Submission Dossier (SEWA-SHADOW-1)
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`
**Security Classification**: `OFFICIAL-SENSITIVE / NHS CLINICAL GOVERNANCE & RESEARCH DOSSIER`
**Sponsor**: SEWA AI Health Technologies / Storegrill Inc Ltd
**Effective Date**: 2026-11-07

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

---
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`

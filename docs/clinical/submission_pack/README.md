# SEWA AI — NHS & Academic Clinical Validation Submission Pack (SEWA-SHADOW-1)

**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.` (Transitioning to Prospective NHS Clinical Verification)  
**Classification**: `OFFICIAL-SENSITIVE / CLINICAL GOVERNANCE & RESEARCH DOSSIER`  
**Location**: `docs/clinical/submission_pack/`  
**Governing Study**: `SEWA-SHADOW-1` (Multicenter Prospective Observational Shadow-Mode Clinical Validation)  
**Target Milestone**: Progression from Pre-Clinical Feasibility (TRL 5) to Prospective Clinical Validation (TRL 6)  
**Effective Date**: 2026-11-07  
**Sponsor**: SEWA AI Health Technologies / Storegrill Inc Ltd  
**Adoption Partners**: Health Innovation West Midlands (HIWM) & Participating NHS Foundation Trusts

---

## Pack Structure & Navigation

This submission pack contains the complete suite of institutional governance, clinical safety, information governance, and IT commissioning documents required to initiate the **SEWA-SHADOW-1** study across any NHS Trust or partner academic university:

### 📂 Root Directory Master Files
* **[`SEWA_AI_Clinical_Validation_Study_Master_Dossier.docx`](file:///c:/sewa_extract/docs/clinical/submission_pack/SEWA_AI_Clinical_Validation_Study_Master_Dossier.docx)**: Full consolidated Master Study Dossier in editable Microsoft Word format (SEWA brand styling, embedded high-resolution vector logos, styled XML table cells).
* **[`SEWA_AI_Clinical_Validation_Study_Master_Dossier.pdf`](file:///c:/sewa_extract/docs/clinical/submission_pack/SEWA_AI_Clinical_Validation_Study_Master_Dossier.pdf)**: Publication-grade PDF with official top running banner (`#408D7B`), statutory footers, and page numbering.
* **[`SEWA_AI_Clinical_Validation_Study_Master_Dossier.md`](file:///c:/sewa_extract/docs/clinical/submission_pack/SEWA_AI_Clinical_Validation_Study_Master_Dossier.md)**: Full master markdown specification.

---

### 🏛️ Pillar 1: NHS Research Ethics & HRA Pack (`Pillar_1_HRA_REC_Ethics/`)
*For submission to the NHS Health Research Authority (HRA), Research Ethics Committees (REC), and Trust R&D offices via the Integrated Research Application System (IRAS).*
1. **`DOC-01: IRAS Research Protocol & Study Specification`**:
   - Primary Endpoint: Split Conformal Risk Control guarantee ($\text{FNR} \le 5.0\%$) at conservative threshold $\lambda = 0.0298$, evaluated via TOP-3 slice mean probability.
   - External holdout validation: CQ500 holdout ($N=386$ holdout studies, 162 positive ICH) achieving observed FNR of $3.70\%$ ($96.3\%$ sensitivity).
   - Sample size calculation: $N=1,500$ prospective head CT examinations ($\ge 250$ confirmed ICH positives) across participating acute sites.
2. **`DOC-02: Section 251 & Informed Consent Waiver Application`**:
   - Legal justification for passive, non-interventional processing of pseudonymized emergency head CTs without individual patient written consent.
   - Governed under the Common Law Duty of Confidentiality, Section 251 of the NHS Act 2006, and the NHS Service Evaluation pathway.
3. **`DOC-03: Investigator's Brochure (IB) & Instructions for Use (IFU)`**:
   - Clinical, preclinical, and technical manual for trial clinicians and investigators.

---

### 🛡️ Pillar 2: Trust Information Governance & Caldicott Pack (`Pillar_2_Information_Governance_Caldicott/`)
*For review and formal sign-off by the Trust Caldicott Guardian, Data Protection Officer (DPO), and Information Governance Lead.*
1. **`DOC-04: Formal Caldicott Guardian Submission Memorandum`**:
   - Point-by-point audit against all 8 Caldicott Principles.
   - De-identification specification conforming to DICOM PS 3.15 Annex E Basic Profile.
   - Direct patient identifiers (Name, NHS Number, DOB, Address, Accession No) permanently stripped at the hospital boundary.
2. **`DOC-05: Turnkey NHS Data Protection Impact Assessment (DPIA)`**:
   - UK GDPR Article 6(1)(e) (Public Task) and Article 9(2)(j) (Scientific Research / Section 19 Data Protection Act 2018).
   - Data flow risk assessment, cryptographic pseudonymization (HMAC-SHA256 salted keys).
3. **`DOC-06: Data Sharing & Processing Agreement (DSA / DPA) Schedule`**:
   - Legal data controller / processor boundary definition and liability schedule.
4. **`DOC-07: National Data Opt-Out (NDOO) Standard Operating Procedure`**:
   - Procedure for cross-referencing and excluding patients with registered NHS opt-outs at the hospital edge gateway.

---

### ⚕️ Pillar 3: NHS Digital Clinical Safety Pack (`Pillar_3_Clinical_Safety_DCB0129_DCB0160/`)
*For review and sign-off by the Trust Chief Clinical Information Officer (CCIO) and Clinical Safety Officer (CSO).*
1. **`DOC-08: DCB0129 Clinical Safety Case Report (CSCR)`**:
   - Manufacturer clinical safety case authored by the Manufacturer Clinical Safety Officer.
   - Demonstration that all clinical hazards have been mitigated to As Low As Reasonably Practicable (ALARP).
2. **`DOC-09: Clinical Hazard Log & ISO 14971 Risk Matrix`**:
   - Comprehensive hazard tracking (**HAZ-001 through HAZ-005**) covering false negatives, calvarial bone artifacts, truncated slices, unauthorized sign-off, and scanner drift.
3. **`DOC-10: Trust DCB0160 Deployment Blueprint & Local Safety Plan`**:
   - Guidelines for the host NHS Trust to conduct local clinical safety assessments and audit compliance.

---

### ⚙️ Pillar 4: Site IT Deployment & Operations Pack (`Pillar_4_Site_IT_and_Operations/`)
*For execution by Trust PACS Administrators, Network Engineers, and Lead Radiologists.*
1. **`DOC-11: Chief Investigator (CI) Terms of Reference & Delegation Log`**:
   - Terms of appointment for the Lead NHS Consultant Neuroradiologist and site research team delegation matrix.
2. **`DOC-12: Organisation Information Document (OID) / Statement of Activities`**:
   - Standard NHS R&D site capability confirmation, equipment requirements, and schedule of events.
3. **`DOC-13: DICOM-TLS Trust PACS Gateway Commissioning SOP`**:
   - Step-by-step SOP configuring **Port 2762 (DICOM-TLS / mTLS BCP 195)** with hospital PACS, AE Title whitelisting (`ALLOWED_AE_TITLES`), and multi-tenant routing (`AE_TENANT_MAP`).
4. **`DOC-14: 3-Reader Neuroradiology Arbitration Panel SOP`**:
   - Gold-standard ground truth protocol: independent double reading, discordance flagging, and 3-consultant arbitration panel review.

---

## Instructions for Use

1. **Customising Placeholders**: Search for bracketed placeholders (e.g. `[Lead Clinician Name]`, `[GMC No.]`, `[Participating NHS Foundation Trust Name]`, `[Site PACS AE Title]`) in the Word documents and replace them with site-specific institutional details.
2. **Generating Fresh PDFs/DOCXs**: Run `python scripts/build_clinical_validation_dossier.py` from the project root to re-compile formatted DOCX and PDF deliverables after editing.
3. **Submission Sequence**:
   - **Step 1**: Send Pillar 2 (`DOC-04`, `DOC-05`, `DOC-06`) to the Trust Caldicott Guardian and DPO.
   - **Step 2**: Submit Pillar 1 (`DOC-01`, `DOC-02`, `DOC-03`) to the Trust R&D Office and HRA / REC.
   - **Step 3**: Submit Pillar 3 (`DOC-08`, `DOC-09`, `DOC-10`) to the Trust CCIO and Clinical Safety Lead.
   - **Step 4**: Hand off Pillar 4 (`DOC-13`) to the PACS Administrator for DICOM-TLS router commissioning.

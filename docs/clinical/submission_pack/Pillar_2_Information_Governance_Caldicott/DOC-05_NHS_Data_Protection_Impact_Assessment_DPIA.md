# DOC-05: Turnkey NHS Data Protection Impact Assessment (DPIA)

**Document Identifier**: `SEWA-GOV-DPIA-001`  
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.` (Transitioning to Prospective NHS Clinical Verification)  
**Security Classification**: `OFFICIAL-SENSITIVE / NHS CLINICAL GOVERNANCE & RESEARCH DOSSIER`  
**Governing Study**: `SEWA-SHADOW-1` (Multicenter Prospective Observational Shadow-Mode Clinical Validation)  
**Target Recipient / Authority**: Data Protection Officer (DPO) and Information Governance Directorate  
**Sponsoring Entity**: SEWA AI Health Technologies / Storegrill Inc Ltd  
**Academic & Adoption Partners**: Health Innovation West Midlands (HIWM) & Participating NHS Foundation Trusts  
**Effective Date**: 2026-11-07  
**Version**: 2.0 (Institutional Master Release)

---

## 1. Project Description & Lawful Basis

* **Project Title**: SEWA-SHADOW-1 Prospective Observational Clinical Validation.
* **Controller**: Participating NHS Foundation Trust.
* **Processor / Technical Partner**: SEWA AI Health Technologies / Storegrill Inc Ltd.

### Lawful Basis under UK GDPR
1. **Article 6(1)(e) (Public Task)**: Processing is necessary for the performance of a task carried out in the public interest and in the exercise of official authority vested in the NHS Trust.
2. **Article 9(2)(j) (Special Category Health Data)**: Processing is necessary for scientific research purposes in accordance with Section 19 of the UK Data Protection Act 2018.

---

## 2. Systematic Description of Processing Operations

1. **Source**: Mirrored DICOM C-STORE network feed from Hospital PACS over internal private VLAN.
2. **Edge Appliance**: Dedicated on-premise Linux container deployed inside the hospital DMZ.
3. **De-Identification**: Fully automated tag stripping conforming strictly to **DICOM PS 3.15 Annex E Basic Application Level Confidentiality Profile**:
   - Scrubbed: PatientName `(0010,0010)`, PatientID `(0010,0020)`, PatientBirthDate `(0010,0030)`, AccessionNumber `(0008,0050)`, InstitutionName `(0008,0080)`.
   - Retained: SliceThickness `(0018,0050)`, KVP `(0018,0060)`, ConvolutionKernel `(0018,1210)`.
4. **Transit Security**: Encrypted tunnel using **mTLS 1.3** (TLS_AES_256_GCM_SHA384) with mutual certificate verification. Zero public internet exposure.

---

## 3. Privacy Risks & Mitigation Analysis

| Identified Risk | Inherent Risk | Technical & Governance Mitigations | Residual Risk |
| :--- | :---: | :--- | :---: |
| **Re-identification via metadata** | High | DICOM PS 3.15 Annex E stripping + salted HMAC-SHA256 pseudonymization. Salt kept strictly within Trust network. | Low |
| **Unauthorized network interception** | High | DICOM-TLS / mTLS on Port 2762. Strict internal Azure VNet LoadBalancer with NetworkPolicy firewall rules. | Very Low |
| **Processing opt-out patient data** | Medium | Automated daily cross-referencing against Trust's NHS National Data Opt-Out mirror; automatic purge before transit. | Very Low |

---
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`

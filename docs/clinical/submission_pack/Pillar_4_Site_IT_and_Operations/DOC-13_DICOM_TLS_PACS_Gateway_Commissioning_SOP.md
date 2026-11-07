# DOC-13: DICOM-TLS PACS Integration & Commissioning Standard Operating Procedure

**Document Identifier**: `SEWA-TECH-SOP-STEP4-001`  
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.` (Transitioning to Prospective NHS Clinical Verification)  
**Security Classification**: `OFFICIAL-SENSITIVE / NHS CLINICAL GOVERNANCE & RESEARCH DOSSIER`  
**Governing Study**: `SEWA-SHADOW-1` (Multicenter Prospective Observational Shadow-Mode Clinical Validation)  
**Target Recipient / Authority**: Trust PACS Managers, Hospital Network Engineers, and SEWA Field Deployment Engineers  
**Sponsoring Entity**: SEWA AI Health Technologies / Storegrill Inc Ltd  
**Academic & Adoption Partners**: Health Innovation West Midlands (HIWM) & Participating NHS Foundation Trusts  
**Effective Date**: 2026-11-07  
**Version**: 2.0 (Institutional Master Release)

---

## 1. Technical Specification & Network Architecture

The SEWA DICOM Ingestion Gateway deploys inside the hospital DMZ on the PACS VLAN, communicating via the standard **DICOM Secure Transport Connection Profile (BCP 195)**.

* **Primary Secure Port**: **Port 2762 (TCP)** with mutual TLS (mTLS).
* **Plain Fallback Port**: Port 11112 (TCP) for legacy internal testing.
* **Supported Ciphers**: `TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256`, `TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384`, and ECDSA equivalents. Minimum version TLS 1.2.
* **Application Entity Titles**:
  - Calling AE Title: `SEWA_DICOM_TLS` (Port 2762) / `SEWA_EDGE` (Port 11112).
  - Called AE Title: Validated against `ALLOWED_AE_TITLES` whitelist.
  - Multi-Tenant Mapping: Resolved dynamically via `AE_TENANT_MAP` (e.g. `TRUST_PACS_1:tenant-trust-01`).

---

## 2. Commissioning & Verification Checklist

1. **Certificate Exchange**:
   - Host Trust exports PACS client certificate or CA root certificate.
   - Mounted as secret `sewa-dicom-tls` (`/certs/ca.crt`).
2. **C-ECHO Verification**:
   - Execute DICOM Verification SCU (echo) from Hospital PACS to `sewa-dicom-ingestion:2762`.
   - Verify `0000,0000 SUCCESS` association acceptance.
3. **AE Title Whitelist Test**:
   - Test association from unlisted AE Title; verify standard PS 3.8 Table 9-21 rejection frame (`CallingAETitleNotRecognized`).
4. **C-STORE Mirror Test**:
   - Send de-identified non-contrast head CT test series. Verify automated receipt, de-identification, and queue dispatch.

---
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`

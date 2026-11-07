# SEWA AI — Clinical Validation Study Submission Dossier (SEWA-SHADOW-1)
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`
**Security Classification**: `OFFICIAL-SENSITIVE / NHS CLINICAL GOVERNANCE & RESEARCH DOSSIER`
**Sponsor**: SEWA AI Health Technologies / Storegrill Inc Ltd
**Effective Date**: 2026-11-07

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

---
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`

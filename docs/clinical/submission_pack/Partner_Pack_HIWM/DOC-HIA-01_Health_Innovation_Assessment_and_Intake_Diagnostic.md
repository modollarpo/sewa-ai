# DOC-HIA-01: Health Innovation Assessment & NHS Intake Diagnostic Dossier

**Document Identifier**: `SEWA-PART-HIA-001`  
**Partner Pack Category**: `Health Innovation West Midlands (HIWM) & AHSN Network`  
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.` (Transitioning to Prospective NHS Clinical Verification)  
**Security Classification**: `OFFICIAL-SENSITIVE / RESEARCH & COMMERCIAL PARTNERSHIP DOSSIER`  
**Governing Study Protocol**: `SEWA-SHADOW-1` (Multicenter Prospective Observational Shadow-Mode Clinical Validation)  
**Target Recipient / Authority**: Health Innovation West Midlands (HIWM), Innovation Advisors & ICS Transformation Leads  
**Commercial Sponsor**: SEWA AI Health Technologies / Storegrill Inc Ltd  
**Academic & Adoption Partners**: Participating University Medical Schools, Health Innovation West Midlands (HIWM), NIHR HealthTech Research Centres  
**Effective Date**: 2026-11-07  
**Version**: 2.0 (Institutional Master Release)

---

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

# DOC-REG-04: UKCA / MHRA Medical Device Regulatory Evidence Generation Plan

**Document Identifier**: `SEWA-PART-REG-004`  
**Partner Pack Category**: `NIHR HealthTech Research Centres & MedConnect-North`  
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.` (Transitioning to Prospective NHS Clinical Verification)  
**Security Classification**: `OFFICIAL-SENSITIVE / RESEARCH & COMMERCIAL PARTNERSHIP DOSSIER`  
**Governing Study Protocol**: `SEWA-SHADOW-1` (Multicenter Prospective Observational Shadow-Mode Clinical Validation)  
**Target Recipient / Authority**: MHRA Approved Bodies, Regulatory Affairs Directors & Quality Assurance Leads  
**Commercial Sponsor**: SEWA AI Health Technologies / Storegrill Inc Ltd  
**Academic & Adoption Partners**: Participating University Medical Schools, Health Innovation West Midlands (HIWM), NIHR HealthTech Research Centres  
**Effective Date**: 2026-11-07  
**Version**: 2.0 (Institutional Master Release)

---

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

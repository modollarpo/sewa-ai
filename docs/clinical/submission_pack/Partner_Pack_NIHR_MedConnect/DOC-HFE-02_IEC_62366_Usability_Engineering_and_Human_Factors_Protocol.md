# DOC-HFE-02: IEC 62366 Usability Engineering & Human Factors Evaluation Protocol

**Document Identifier**: `SEWA-PART-HFE-002`  
**Partner Pack Category**: `NIHR HealthTech Research Centres & MedConnect-North`  
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.` (Transitioning to Prospective NHS Clinical Verification)  
**Security Classification**: `OFFICIAL-SENSITIVE / RESEARCH & COMMERCIAL PARTNERSHIP DOSSIER`  
**Governing Study Protocol**: `SEWA-SHADOW-1` (Multicenter Prospective Observational Shadow-Mode Clinical Validation)  
**Target Recipient / Authority**: NIHR Human Factors Specialists, IEC 62366 Usability Engineers & Clinical Safety Officers  
**Commercial Sponsor**: SEWA AI Health Technologies / Storegrill Inc Ltd  
**Academic & Adoption Partners**: Participating University Medical Schools, Health Innovation West Midlands (HIWM), NIHR HealthTech Research Centres  
**Effective Date**: 2026-11-07  
**Version**: 2.0 (Institutional Master Release)

---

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

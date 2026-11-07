# DOC-PPIE-03: Patient & Public Involvement (PPIE) & CORE20PLUS5 Health Inequalities Strategy

**Document Identifier**: `SEWA-PART-PPIE-003`  
**Partner Pack Category**: `NIHR HealthTech Research Centres & MedConnect-North`  
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.` (Transitioning to Prospective NHS Clinical Verification)  
**Security Classification**: `OFFICIAL-SENSITIVE / RESEARCH & COMMERCIAL PARTNERSHIP DOSSIER`  
**Governing Study Protocol**: `SEWA-SHADOW-1` (Multicenter Prospective Observational Shadow-Mode Clinical Validation)  
**Target Recipient / Authority**: NIHR PPIE Panels, Patient Advocacy Groups, NHS Trust Inclusion Directors & Public Evaluators  
**Commercial Sponsor**: SEWA AI Health Technologies / Storegrill Inc Ltd  
**Academic & Adoption Partners**: Participating University Medical Schools, Health Innovation West Midlands (HIWM), NIHR HealthTech Research Centres  
**Effective Date**: 2026-11-07  
**Version**: 2.0 (Institutional Master Release)

---

## 1. National Standards for Public Involvement

Public involvement is fundamental to ethical, trustworthy artificial intelligence deployment in the NHS. This Strategy adheres to the **UK Standards for Public Involvement** (Inclusive Opportunities, Working Together, Support & Learning, Governance, Communications, Impact).

The study protocol actively partners with patient advocacy organizations, including the **Stroke Association (West Midlands)**, **Headway UK (Brain Injury Association)**, and local Healthwatch panels.

---

## 2. Patient & Public Advisory Panel (PPAP) Terms of Reference

1. **Panel Composition**: 8–10 members, comprising stroke survivors, family carers of traumatic brain injury patients, and public representatives reflecting the demographic diversity of the West Midlands.
2. **Remit & Activities**:
   - Reviewing patient-facing transparency documentation, hospital posters, and opt-out information notices.
   - Assessing the ethical acceptability of autonomous shadow-mode AI auditing of routine NHS head CTs.
   - Providing direct input into the plain-language summary of clinical results and public dissemination materials.
3. **Remuneration**: Panel members are reimbursed for their time and contribution in accordance with standard **NIHR Payment Guidance for Researchers and Public Contributors**.

---

## 3. NHS England CORE20PLUS5 Health Inequalities Impact Assessment

The West Midlands has one of the most ethnically diverse and socioeconomically varied populations in the UK. Under the NHS England **CORE20PLUS5** framework, the study systematically verifies that the algorithm does not propagate or amplify health inequalities:

```
┌────────────────────────────────────────────────────────────────────────┐
│           CORE20PLUS5 SUBGROUP FAIRNESS AUDIT IN SEWA-SHADOW-1         │
├────────────────────────────────────────────────────────────────────────┤
│ • CORE 20: Performance evaluated across Index of Multiple Deprivation │
│   (IMD Quintiles 1 to 5) to ensure equal diagnostic sensitivity.      │
│ • PLUS: Dedicated stratification across South Asian, Black, and Mixed  │
│   ethnic groups to verify bone calvarial thickness & parenchymal      │
│   contrast consistency across diverse populations.                     │
│ • 5 CLINICAL AREAS: Direct targeting of Cardiovascular & Stroke Care  │
│   early diagnosis to prevent long-term neurological disability.        │
└────────────────────────────────────────────────────────────────────────┘
```

| Demographic Subgroup | Parity Metric | Fairness Threshold | Audit Action |
| :--- | :--- | :---: | :--- |
| **Sex** (Male vs Female) | Disparate Impact Ratio / Sensitivity parity | $0.90 \le \text{Ratio} \le 1.10$ | Continuous monitoring in statistical review. |
| **Age** ($< 65$, $65 - 80$, $> 80$ yrs) | False Negative Rate (FNR) parity | FNR $\le 5.0\%$ in all groups | Prevents age-related atrophy masking bleeds. |
| **Ethnicity** (White, Asian, Black) | AUROC / Equalized Odds | $\Delta \text{AUROC} \le 0.03$ | Verification of AdaBN cross-population stability. |
| **Deprivation Quintile** (IMD 1 vs 5) | Time-to-Notification parity | No statistically significant delta ($p > 0.05$) | Ensures urban trauma sites receive identical speed. |

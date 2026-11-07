# DOC-SAP-03: Independent Statistical Analysis Plan (SAP) & Authorship Charter

**Document Identifier**: `SEWA-PART-SAP-003`  
**Partner Pack Category**: `Academic University Partners & Co-Sponsors`  
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.` (Transitioning to Prospective NHS Clinical Verification)  
**Security Classification**: `OFFICIAL-SENSITIVE / RESEARCH & COMMERCIAL PARTNERSHIP DOSSIER`  
**Governing Study Protocol**: `SEWA-SHADOW-1` (Multicenter Prospective Observational Shadow-Mode Clinical Validation)  
**Target Recipient / Authority**: Academic Biostatistics Departments, Trial Steering Committees & Journal Editors  
**Commercial Sponsor**: SEWA AI Health Technologies / Storegrill Inc Ltd  
**Academic & Adoption Partners**: Participating University Medical Schools, Health Innovation West Midlands (HIWM), NIHR HealthTech Research Centres  
**Effective Date**: 2026-11-07  
**Version**: 2.0 (Institutional Master Release)

---

## 1. Introduction & Study Objectives

This Statistical Analysis Plan (SAP) specifies the formal biostatistical methodology, sample size power calculations, hypothesis testing procedures, and missing data handling strategies for protocol **`SEWA-SHADOW-1`**.

This document is finalized and pre-registered prior to the unblinding of any prospectively collected clinical study data, ensuring scientific reproducibility and eliminating risks of p-hacking, retrospective threshold optimization, or outcome reporting bias.

---

## 2. Study Hypotheses & Primary Endpoints

### 2.1 Primary Endpoint: Clinical Sensitivity for Intracranial Haemorrhage (ICH)
The primary diagnostic objective is to evaluate whether the autonomous triage engine achieves an overall study-level sensitivity of $\ge 95.0\%$ for acute Intracranial Haemorrhage (ICH) on unselected emergency head CTs.

- **Null Hypothesis ($H_0$)**: The true sensitivity of SEWA AI is less than or equal to $90.0\%$ ($p \le 0.90$).
- **Alternative Hypothesis ($H_1$)**: The true sensitivity of SEWA AI is greater than $90.0\%$ ($p > 0.90$), targeting an observed operating sensitivity of $\ge 95.0\%$ at the pre-registered conformal threshold $\lambda = 0.0298$.

### 2.2 Secondary Endpoints
1. **Subtype Recall**: Diagnostic sensitivity across the five anatomical haemorrhage compartments:
   - Intraparenchymal Haemorrhage (IPH)
   - Subarachnoid Haemorrhage (SAH)
   - Subdural Haematoma (SDH)
   - Extradural / Epidural Haematoma (EDH)
   - Intraventricular Haemorrhage (IVH)
2. **Specific Potential for Safe Worklist Auto-Clearing**: Specificity and Negative Predictive Value (NPV) among true negative (unremarkable) examinations at $\lambda = 0.0298$.
3. **Secondary Safety Gate Interception Rate**: Audit of the Out-of-Distribution (RMD) and Epistemic Uncertainty (MC-Dropout) safety gates in flagging complex or atypical presentations.
4. **Time-to-Notification Benefit**: Virtual time difference between the automated push notification timestamp and the actual attending consultant radiologist sign-off timestamp.

---

## 3. Sample Size Calculation & Statistical Power

Sample size determination was conducted in accordance with Flahault et al. (2005) for diagnostic sensitivity verification:

$$\text{Required Positive Cases } (n_{\text{pos}}) = \frac{Z_{1-\alpha/2}^2 \cdot P \cdot (1 - P)}{W^2}$$

- Expected Sensitivity ($P$): $96.0\%$
- Acceptable Half-Width Confidence Interval ($W$): $\pm 3.0\%$ (target lower 95% CI bound $> 92.0\%$)
- Significance Level ($\alpha$): $0.05$ (two-sided, $Z_{0.975} = 1.96$)
- Calculated minimum positive cohort: **$n_{\text{pos}} = 164$ confirmed ICH cases**.

Based on an estimated real-world NHS Emergency Department emergency non-contrast head CT positivity prevalence of **$14.0\%$** for acute trauma and suspected stroke:

$$N_{\text{total}} = \frac{n_{\text{pos}}}{\text{Prevalence}} = \frac{164}{0.14} \approx 1,171 \text{ consecutive scans}$$

**Target Prospective Sample Size**: **$N = 1,200$ consecutive unselected adult head CT examinations**, providing $> 90\%$ statistical power.

---

## 4. Statistical Methods & Performance Evaluation

| Metric | Mathematical Definition | 95% Confidence Interval Method | Target Benchmark |
| :--- | :--- | :--- | :---: |
| **Sensitivity** | $\text{TP} / (\text{TP} + \text{FN})$ | Clopper-Pearson Exact Binomial | $\ge 95.0\%$ (Lower CI $> 90.0\%$) |
| **Specificity** | $\text{TN} / (\text{TN} + \text{FP})$ | Wilson Score Interval | $\ge 80.0\%$ |
| **Negative Predictive Value (NPV)** | $\text{TN} / (\text{TN} + \text{FN})$ | Standard logit transform | $\ge 99.0\%$ |
| **Positive Predictive Value (PPV)** | $\text{TP} / (\text{TP} + \text{FP})$ | Standard logit transform | Characterised |
| **Positive Likelihood Ratio ($LR^+$)** | $\text{Sensitivity} / (1 - \text{Specificity})$ | Simel et al. log-method | $> 5.0$ |
| **Negative Likelihood Ratio ($LR^-$)** | $(1 - \text{Sensitivity}) / \text{Specificity}$ | Simel et al. log-method | $< 0.05$ |
| **Area Under ROC Curve (AUROC)** | Non-parametric trapezoidal integration | DeLong et al. (1988) | $\ge 0.950$ |

---

## 5. Independent Reference Ground Truth & Arbitration

Ground truth is established via a blinded, independent three-reader panel of UK GMC-registered Consultant Neuroradiologists:
1. **Readers 1 & 2**: Blinded to AI outputs and to each other, independently review thin-slice non-contrast series.
2. **Concordance**: Concordant agreement between Readers 1 and 2 forms the ground truth.
3. **Reader 3 (Arbitration)**: In any case of discordance (positive vs negative, or subtype disagreement), Reader 3 performs blinded adjudication. The majority consensus ($2/3$) forms the definitive statutory ground truth.
4. **Follow-Up Clinical Verification**: For all discordant or borderline cases, 30-day clinical electronic health record (EHR) discharge summaries, subsequent MRI, or neurosurgical operative notes are cross-referenced to eliminate false-negative radiological baseline error.

---

## 6. ICMJE Authorship Charter

Publication of study results shall adhere strictly to International Committee of Medical Journal Editors (ICMJE) criteria. Every author must meet all four core conditions:
1. Substantial contributions to study conception/design, data acquisition, or analysis/interpretation.
2. Drafting the work or revising it critically for intellectual content.
3. Final approval of the version to be published.
4. Agreement to be accountable for all aspects of the work.

| Author Category | Roles & Personnel | Author Order & Attribution |
| :--- | :--- | :--- |
| **Lead / Senior Academic** | Academic Chief Investigator, Chair of Neuroradiology | First Author / Senior Corresponding Author |
| **Lead Biostatistician** | University Medical School Biostatistician | Co-First / Second Author (Statistical Methodology) |
| **Clinical Co-Investigators** | Site Consultant Radiologists & Emergency Medicine Leads | Middle Authors (Clinical Ground Truth & Oversight) |
| **Industry AI Engineers** | SEWA AI Chief Scientist & Clinical Safety Officer | Middle / Senior Technical Co-Authors |
| **NHS Innovation Partners** | HIWM & NIHR Academic Advisors | Named Contributors / Study Group Acknowledgement |

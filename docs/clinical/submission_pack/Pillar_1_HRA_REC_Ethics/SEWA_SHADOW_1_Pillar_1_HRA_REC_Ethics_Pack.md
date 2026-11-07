# SEWA AI — Clinical Validation Study Submission Dossier (SEWA-SHADOW-1)
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`
**Security Classification**: `OFFICIAL-SENSITIVE / NHS CLINICAL GOVERNANCE & RESEARCH DOSSIER`
**Sponsor**: SEWA AI Health Technologies / Storegrill Inc Ltd
**Effective Date**: 2026-11-07

---

## Pillar 1: NHS Research Ethics & Clinical Study Protocol

### 1.1 Study Identification & Governance Framework
* **Full Title**: Multicenter Prospective Observational Shadow-Mode Clinical Validation of Multimodal Artificial Intelligence with Metacognitive Safety Gating for Acute Head CT Triage (`SEWA-SHADOW-1`).
* **Protocol Code**: `SEWA-CLIN-PROT-001` (Version 2.0).
* **Research Phase**: Prospective Observational Shadow Validation (Target: Progression from TRL 5 Pre-Clinical to TRL 6 Clinical Validation).
* **Research Ethics Pathway**: 
  * *Primary Pathway*: Approved by participating Trust Caldicott Guardians, Information Governance leads, and R&D Directors as an **NHS Clinical Service Evaluation and Quality Improvement Project**.
  * *Secondary Pathway*: If multi-center research classification is required by Trust R&D, submission via the **Integrated Research Application System (IRAS)** to an NHS Research Ethics Committee (REC).

### 1.2 Study Objectives & Endpoints

| Endpoint Category | Metric / Specification | Target Threshold | Clinical Rationale |
| :--- | :--- | :---: | :--- |
| **Primary Safety Endpoint** | Conditional False Negative Rate (FNR) on acute ICH at $\lambda = 0.0298$ | $\text{FNR} \le 5.0\%$<br>($\ge 95.0\%$ Sensitivity) | Ensures near-zero risk of falsely prioritizing positive haemorrhage as routine normal. |
| **Primary Efficiency Endpoint** | Time-to-Notification for Critical Findings | $\le 10 \text{ minutes}$ from scan completion | Accelerates triage queue placement vs standard NHS out-of-hours baseline (120–240 mins). |
| **Secondary Subtype Recall** | Sensitivity across individual ICH subtypes (IPH, SDH, EDH, IVH, SAH) | Reported separately;<br>SAH target $\ge 88.0\%$ | Prevents conflating overall high sensitivity with subtle subarachnoid haemorrhage detection. |
| **Secondary Gate Interception** | Proportion of classifier false negatives flagged by secondary OOD / Epistemic gates | Exploratory reporting;<br>audit benchmark: 2/6 flagged | Evaluates Relative Mahalanobis ($RMD > 52.05$) and MC-Dropout variance ($\tau_{\text{epi}} > 3.50 \times 10^{-4}$). |
| **Technical Reliability** | Pipeline success rate & fail-closed execution | $\ge 99.5\%$ complete pipeline;<br>$100\%$ fail-closed on corrupt data | Corrupt DICOMs, missing slices, or timeouts fail directly to HUMAN REVIEW (`requiresHumanReview: true`). |

### 1.3 Statistical Analysis Plan (SAP) & Sample Size Calculation
* **Statistical Hypothesis**: $H_0: \text{FNR} > 0.05$ versus $H_1: \text{FNR} \le 0.05$.
* **Power & Sample Size**: Based on binomial exact test for non-inferiority with $\alpha = 0.05$ and $80\%$ statistical power, a minimum of **250 confirmed positive ICH examinations** are required across participating centers. Assuming a baseline emergency department head CT acute haemorrhage prevalence of $15\%$, the study cohort target is **$N = 1,667$ consecutive emergency head CT examinations** ($1,500$ evaluable complete studies).
* **Slice Aggregation Standard**: Pre-registered **TOP-3 Slice MEAN Probability** rule:
  $$S(X) = \frac{1}{3} \sum_{i=1}^3 p_{(i)}$$
  where $p_{(1)} \ge p_{(2)} \ge \dots \ge p_{(8)}$ represent the descending slice probability distribution across 8 subsampled axial slices. MAX slice probability is reported in parallel for full transparency.

### 1.4 Independent Neuroradiology Panel Arbitration
Clinical ground-truth is established via post-hoc independent panel review:
1. **Initial Clinical Report**: The original NHS Trust attending radiologist report is extracted.
2. **Independent Double Reading**: Two independent Consultant Neuroradiologists, blinded to each other, to original clinical reports, and to SEWA AI outputs, independently review the study stack.
3. **Arbitration Panel**: In the event of discrepancy between the readers or with the original report, an Arbitration Panel of 3 Senior Consultant Neuroradiologists adjudicates the case with unblinded access to all annotations, clinical history, and follow-up imaging (e.g., 24-hour repeat CT or MRI). The panel determination constitutes the definitive study gold standard.

### 1.5 Research Ethics & Consent Waiver Justification
A waiver of individual patient informed consent is justified under UK National Health Service research regulations:
* **Zero Clinical Risk**: Software operates in a passive, non-interventional shadow mode. No clinical decisions, treatments, or discharge pathways are influenced by software output.
* **Prohibitive Impracticability**: Over 80% of emergency head CT patients suffer acute trauma, altered consciousness, stroke, or severe distress; obtaining prospective written informed consent prior to emergency scanning would introduce severe selection bias and delay life-saving imaging.
* **Pseudonymized Data Processing**: Direct identifiers are permanently stripped at the hospital boundary before processing.

---

---
**Statutory Marking**: `FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.`

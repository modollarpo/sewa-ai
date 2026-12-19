# Gate 2A Cohort Acquisition Plan (Working)

**Document status:** Working planning document. Not approval to access data. Not clinical evidence.
**Prepared:** 2026-12-19
**Marking:** **FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.**

## 1. Gate 2A requirement (must satisfy all)

- Independent, **patient-disjoint**, **non-CQ500/non-RSNA** adult non-contrast head CT (NCCT) cohort.
- `N >= 500` studies total, `>= 100` ICH-positive, `>= 400` ICH-negative.
- Reference standard: `>= 2` blinded Consultant Radiologists (FRCR) with third-reader adjudication for disagreement.
- Calibration and evaluation partitions must be patient/study disjoint and frozen before lock.
- Thresholds (`lambda_v3`, `T_v3`, `tau_ood_v3`, `tau_epi_v3`) derived only on calibration partition; evaluation used once after lock.
- Independent biostatistician verification + CI/sponsor sign-off before lock is treated as signed.

## 2. Why this cannot be "done by code alone"

The missing item is governed clinical data + governance + blinded readers, not a script. We can prepare templates/tooling, but acquiring/using a cohort requires:

- data owner agreement (DUA/DTA/DSA as applicable)
- ethics/governance route (HRA/REC/CAG/Trust IG as applicable)
- de-identification/pseudonymisation and access controls
- documented provenance proving non-CQ500/non-RSNA and no train/calibration leakage
- named FRCR readers and adjudication workflow
- independent biostatistician + SAP/sign-off

## 3. Realistic acquisition routes

### Route A — UK NHS retrospective de-identified cohort (preferred for UK Gate 2A claim)
**What:** Retrospective adult NCCT head studies from NHS Trust PACS/RIS, de-identified/pseudonymised, with radiology reports and/or image review labels.

**Pros:** Clinically relevant UK domain; supports Trust pathway credibility.
**Blockers:** Requires Trust sponsor/CI, DSA/DPIA, IG approvals, HRA/REC/CAG position as applicable, image extraction/anonymisation workflow, reader time.

**How to start (actionable):**
1. Identify 1-2 candidate Trusts with NCCT volume and PACS export capability.
2. Request feasibility counts only (no patient data): adult NCCT head studies in date range, ICH+/ICH- estimate, scanner mix, thin-slice availability.
3. Confirm governance route and whether CAG s251/support is needed (per resolved CAG determination).
4. Execute DSA/DPIA and data extraction spec (hashed study IDs, DICOM de-ID, minimum metadata).
5. Build cohort manifest (hashed IDs only) and provenance attestation.

### Route B — UK research data platform / Secure Data Environment (SDE) / HDR UK route
**What:** Access imaging/linked metadata via approved research platform/SDE where available.

**Pros:** Governed access, audit trail.
**Blockers:** Imaging availability varies by SDE/site; approval timelines; may not provide pixel data needed for model calibration.

**How to start:** Search HDR UK Gateway / local SDE catalogue for CT head/NCCT imaging datasets; confirm pixel access, label availability, and export permissions for model evaluation.

### Route C — Public non-CQ500/non-RSNA research dataset (feasibility-only unless governance/independence criteria met)
**Examples seen in public literature/repos (must be vetted):** PhysioNet CT-ICH (v1.3.1, 75 subjects, ~2,814 slices; credentialed, restricted license), BHX/other datasets, institutional releases. **Most are too small or not study-disjoint independent in the required sense.**

**Pros:** Faster technical plumbing.
**Blockers:** Usually too small for Gate 2A (`N>=500`, `>=100` positives at study level), label granularity mismatch (slice vs study), license restrictions (PhysioNet restricted), domain mismatch, and may not be acceptable as "independent external cohort" for the claim.

**Use only for:** engineering dry-runs. Do **not** label as Gate 2A pass.

### Route D — Commercial/academic annotated dataset vendor or research collaborator
**What:** Licensed dataset/annotation service with documented provenance and rights for this use.

**Pros:** Faster than NHS extraction if contractable.
**Blockers:** Cost, license terms, provenance proof (non-CQ500/non-RSNA), UK clinical representativeness, DPA/contracting.

## 4. Minimum data package required before calibration

For every candidate study (hashed ID only in working manifests):

- `study_uid_hash` (SHA-256 of source StudyInstanceUID + secret salt held by data custodian)
- `patient_uid_hash` (SHA-256; used only for disjointness proof)
- acquisition date bucket (not exact date if not needed), scanner/site profile (anonymised code)
- modality = CT, head NCCT confirmed
- slice count / reconstruction info
- ICH label (positive/negative) and subtype(s) if available
- label source (report NLP, radiologist read, consensus)
- exclusion reason (if excluded)
- split eligibility (`calibration`/`evaluation`/`excluded`) assigned by pre-registered rule

No raw patient identifiers, names, DOB, NHS number, addresses, or raw accession numbers in repo manifests.

## 5. Recommended target composition

- Total qualifying studies: >= 500 (target 700-1000 for margin)
- Positives: >= 100 (target 150+)
- Negatives: >= 400
- Scanner/site diversity: >= 2 sites/scanner profiles if possible
- Include subtypes: IPH, SDH, SAH, EDH, IVH where available (report separately; do not hide SAH-specific performance)
- Adult NCCT only; exclude contrast/post-op where protocol requires

## 6. Disjointness / leakage controls

- Exclude any study/patient overlapping CQ500, RSNA ICH datasets, or prior v2a1 training/calibration sources.
- Exclude duplicate patients across calibration/evaluation.
- Freeze manifest hashes before calibration.
- Record all exclusions with reasons.
- Keep calibration partition inaccessible to evaluation reporting until after lock.

## 7. Practical "can we do this ourselves?" assessment

- **We can do ourselves now:** templates, schema, hashing process, QC scripts, dry-run lock generator on synthetic data, outreach/data-request pack text.
- **We cannot do ourselves now:** obtain real NHS/third-party patient CT data, obtain ethics/governance approvals, perform FRCR blinded reads, sign SAP/lock, or claim Gate 2A pass.
- **Smallest real next step:** send a feasibility data-request (counts only, no patient data) to candidate NHS Trust/academic data custodian asking for adult NCCT volume and ICH+/ICH- counts over a defined period, plus governance route.

## 8. Suggested outreach ask (counts only)

Ask for:
- number of adult NCCT head studies (date range)
- estimated ICH-positive / ICH-negative counts
- number of unique patients
- scanner vendors/models/counts
- availability of radiology reports and/or prior labels
- export/de-identification capability
- governance route and expected timeline

This can be done before any patient data transfer.
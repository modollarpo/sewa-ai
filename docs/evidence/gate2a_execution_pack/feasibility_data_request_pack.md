# Gate 2A Feasibility-Only Data Request Pack (Template)

**Document status:** Working template. Not sent. Not a data access request for patient-level data. Not governance approval.
**Prepared:** 2026-12-19
**Marking:** **FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.**

## 1. Purpose

Prepare a **feasibility-only** request to an NHS Trust / academic imaging custodian / Secure Data Environment (SDE) to confirm whether an independent cohort may exist for Gate 2A.

This request asks for **aggregate counts and capability information only**. It does **not** request patient-level data, images, reports, identifiers, or pseudonymised records.

## 2. Gate 2A cohort requirement (context for feasibility)

To qualify for Gate 2A, a future cohort must be:

- independent, patient-disjoint, **non-CQ500/non-RSNA**
- adult non-contrast head CT (NCCT)
- `N >= 500` studies total
- `>= 100` ICH-positive
- `>= 400` ICH-negative
- suitable for blinded reference reads (`>=2` Consultant Radiologists, FRCR) and adjudication
- documented with provenance and disjointness evidence

This request is only to assess feasibility. It does not start Gate 2A.

## 3. What is requested (counts/capability only)

| Field | Requested detail |
|---|---|
| Adult NCCT head volume | Estimated number of adult non-contrast head CT studies for a defined period (e.g. last 12/24/36 months), by month/year if available |
| ICH-positive count | Estimated number/proportion of ICH-positive studies (by report label or existing coding, if available) |
| ICH-negative count | Estimated number/proportion of ICH-negative studies |
| Unique patients | Estimated number of unique patients represented (to assess patient-disjointness feasibility) |
| Scanner mix | Scanner vendors/models/sites/count distribution if available (aggregated) |
| Slice/reconstruction profile | Typical slice thickness/reconstruction availability (aggregated) |
| Report/label availability | Whether radiology reports exist; whether structured labels/codes exist; whether subtype labels (IPH/SDH/SAH/EDH/IVH) are available; label source/quality caveats |
| De-identification/export capability | Ability to de-identify/pseudonymise DICOM and metadata; export format; hashed ID support; who performs de-ID; onsite/remote processing constraints |
| Pixel + label access | Whether pixel data (DICOM/NIfTI) and corresponding labels can be made available for approved research/validation under governance (not requested now) |
| Governance route | Local IG/R&D route; DPIA/DSA requirements; HRA/REC/CAG position if applicable; SDE route if applicable |
| Timeline | Estimated timeline for feasibility confirmation, governance approvals, and (if approved later) data access/extract |
| Provenance/independence | Confirmation that cohort would be local/independent and not CQ500/RSNA-derived |
| Contact | Named data custodian/R&D/IG contact or generic inbox for next step |

## 4. What is NOT requested

- No patient-level data.
- No images (DICOM/NIfTI), no radiology reports, no free text.
- No patient identifiers (names, DOB, NHS number, address, phone, email, accession numbers, UIDs).
- No pseudonymised row-level export.
- No data transfer at this stage.

## 5. Governance / safety wording to include

- Request is feasibility-only (aggregate counts/capability).
- No patient-level data requested or accepted at this stage.
- Any future access would be subject to appropriate sponsor/Trust approvals, DPIA/DSA, IG review, and HRA/REC/CAG requirements as applicable.
- No autonomous clinical use; SEWA XAI outputs require consultant radiologist sign-off. (Context only; not a clinical claim.)
- All work remains marked: **FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.**

## 6. HDR UK Gateway / SDE discovery checklist

Use HDR UK Gateway/SDE only for discovery and access-route confirmation:

- [ ] Identify candidate dataset/data custodian (NHS Trust, SDE, academic imaging archive).
- [ ] Confirm dataset includes **adult non-contrast head CT** (not mixed modalities unless filterable).
- [ ] Confirm **pixel access** is possible for approved users (not metadata-only).
- [ ] Confirm **labels/outcomes** are available (ICH+/ICH-, subtype where possible) and label provenance.
- [ ] Confirm counts can meet/approach `N>=500`, `>=100` ICH+, `>=400` ICH-.
- [ ] Confirm cohort can be **non-CQ500/non-RSNA** and provenance is documented.
- [ ] Confirm patient-level disjointness can be assessed (hashed IDs under governance).
- [ ] Confirm governance route/timeline (local IG, DSA/DPIA, HRA/REC/CAG/SDE).
- [ ] Confirm export/de-identification constraints and costs/timeline.

## 7. Email template (copy/paste)

**Subject:** Feasibility-only enquiry: adult NCCT head CT aggregate counts for research validation (no patient data)

Dear [NAME / Data Custodian / R&D / Imaging Research Team],

I am contacting you on behalf of SEWA XAI (Storegrill Inc Ltd) to make a **feasibility-only** enquiry. We are assessing whether an independent, de-identified adult non-contrast head CT (NCCT) cohort may be available for future retrospective validation of a head-CT triage safety workflow under appropriate governance.

At this stage we are **not** requesting patient-level data, images, reports, or identifiers. We are only requesting aggregate feasibility information (counts/capability), if available.

If possible, could you please advise on:

1. Estimated adult NCCT head CT study volume for [DATE RANGE, e.g. Jan 2023–Dec 2025] (and unique patient count if available).
2. Estimated ICH-positive and ICH-negative counts/proportions (and whether subtype labels such as IPH/SDH/SAH/EDH/IVH are available).
3. Scanner mix (vendor/model/site distribution, aggregated) and typical slice/reconstruction profile.
4. Availability of radiology reports and/or structured labels, and label provenance/quality caveats.
5. De-identification/pseudonymisation and export capability (DICOM/NIfTI, hashed IDs, who performs de-ID, onsite/SDE constraints).
6. Whether pixel data and corresponding labels could be made available for an approved future study (subject to governance), and the applicable governance route (local IG/R&D, DPIA/DSA, HRA/REC/CAG/SDE as applicable).
7. Expected timeline and the appropriate contact for next steps.

For context, the future validation design would require an independent patient-disjoint cohort (non-CQ500/non-RSNA), with minimum target counts of N>=500 studies (>=100 ICH-positive, >=400 ICH-negative). Any future access would be subject to the required approvals and agreements.

If helpful, I can provide a one-page summary of the feasibility criteria and the exact aggregate fields requested.

Thank you for your time.

Kind regards,  
[NAME]  
[ROLE]  
SEWA XAI / Storegrill Inc Ltd  
[EMAIL]  
[PHONE]  
[DATE]

## 8. One-page summary (for attachment/body)

**Feasibility-only request (no patient-level data):** aggregate counts/capability for adult NCCT head CT cohort.

**Needed to assess feasibility:**
- Adult NCCT head study volume + unique patients ([DATE RANGE])
- Estimated ICH+ / ICH- counts
- Scanner mix and slice/reconstruction profile
- Radiology report / label / subtype availability and provenance
- De-identification/pseudonymisation and export capability
- Pixel+label access route under governance (future, if approved)
- Governance route and timeline (IG/R&D/DPIA/DSA/HRA/REC/CAG/SDE as applicable)

**Not requested now:** patient-level data, images, reports, identifiers, or pseudonymised exports.

## 9. Internal handling notes

- Do not send to real contacts without sponsor approval and correct sender identity.
- Do not include unverified claims, named clinicians, or regulatory approvals.
- Keep records of who was contacted, date, and response in the evidence pack (no sensitive data).
- If a custodian offers patient-level data, stop and route through governance/DPIA/DSA/HRA/REC/CAG as applicable before accepting.
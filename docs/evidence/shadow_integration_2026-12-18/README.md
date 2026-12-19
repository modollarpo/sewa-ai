# Live shadow integration evidence — 2026-12-18

FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.

This folder archives live shadow integration captures taken in the `sewa-shadow` namespace before cleanup. No Trust EHR/PACS was used. No patient data was used. No clinical activation was performed.

## Captures

| File | What it proves |
|---|---|
| `live_mllp_ack_capture.json` | Real compiled backend `sendHL7ORU` (`/app/dist/services/hl7Service.js` in `sewa-ai/sewa-backend-6c96cb4f54-7tvp4`) sent an MLLP-framed ORU^R01 to a live TCP listener inside `sewa-shadow/sewa-triage-6f75999b66-wmgtq` (`10.10.1.114:2580`) and received `MSA|AA` with matching message control ID. |
| `live_orthanc_stow_rs_capture.json` | Real compiled backend `buildDicomBasicTextSR` + DICOMweb STOW-RS POST (`/app/dist/services/pacsService.js` in `sewa-ai/sewa-backend-6c96cb4f54-7tvp4`) stored a Basic Text SR in live Orthanc (`sewa-shadow/sewa-shadow-orthanc`, `orthancteam/orthanc:24.12.0`) and received HTTP 200 application/dicom+json confirmation. |

## Scope and limits

- Shadow evidence only. It is not a Trust integration.
- The MLLP listener was a controlled shadow listener, not a hospital RIS/EHR.
- Orthanc ran with DICOM-web enabled and auth disabled for isolated shadow testing only.
- Existing shadow Orthanc state also contained a prior live test study from 2026-12-17; this capture adds a new 2026-12-19 study and records its Orthanc study ID.
- `sewa-shadow` should remain until these captures are accepted as the required pre-cleanup evidence.

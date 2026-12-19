# Backend integration-test evidence — 2026-12-18

FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.

Command captured:

```text
npm --prefix backend test -- --runInBand src/__tests__/hl7MllpRouting.test.ts src/__tests__/pacsService.test.ts src/__tests__/fhirSyncWorker.test.ts
```

Result: exit code `0`; **3 suites passed, 6 tests passed**.

Evidence scope:

| Test | Proves |
|---|---|
| `hl7MllpRouting.test.ts` | ORU^R01 is framed over TCP MLLP to the tenant endpoint and an `MSA|AA` ACK is received. |
| `pacsService.test.ts` | A DICOM Part 10 Basic Text SR is built and posted as multipart/related `application/dicom` to the tenant STOW-RS `/studies` endpoint. |
| `fhirSyncWorker.test.ts` | Approved reports with `fhirDiagnosticReportId: null` are retried and the returned FHIR ID is persisted. |

This is executable repository-test evidence. It is **not** a live Trust EHR/PACS integration. Live Orthanc STOW-RS and live MLLP ACK captures from `sewa-shadow` remain separate evidence; do not delete `sewa-shadow` until those captures are archived.

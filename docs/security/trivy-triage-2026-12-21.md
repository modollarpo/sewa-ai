# Trivy findings triage — 2026-12-21

**Scope:** Vulnerability Scan job in `deploy.yml`, run `50724554893` (PR for ACR credential removal). Trivy v0.77.0, `severity: CRITICAL,HIGH`, `ignore-unfixed: true` (only findings with an available fix are counted).
**Status:** Gate is **advisory** (`exit-code: 0`) on `main`. Enforcement is re-enabled once the baseline is cleared or exceptions are documented.
**Marking:** FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.

## Counts by target (fixed-available HIGH/CRITICAL)

| Target | Type | Findings | Notes |
|---|---|---|---|
| `backend/package-lock.json` | npm | 142 | Duplicate lockfile with `yarn.lock` |
| `backend/yarn.lock` | yarn | 134 | Duplicate lockfile with `package-lock.json` |
| `mobile/package-lock.json` | npm | 52 | Confirm whether mobile is deployed |
| `frontend/package-lock.json` | npm | 37 | Production frontend |
| `docs-tools/package-lock.json` | npm | 7 | Tooling only; not in runtime image |
| `enterprise-pdf/package-lock.json` | npm | 2 | Confirm whether deployed |
| `ai-services/mammography/requirements.txt` | pip | 50 | Shared ML base dependencies |
| `ai-services/pathology/requirements.txt` | pip | 50 | Shared ML base dependencies |
| `ai-services/retinal/requirements.txt` | pip | 50 | Shared ML base dependencies |
| `ai-services/triage/requirements.txt` | pip | 50 | Production triage engine |
| `ai-services/uncertainty/requirements.txt` | pip | 50 | Production uncertainty engine |
| `edge/requirements.txt` | pip | 44 | Edge node |
| `ai-services/continuous-learning/requirements.txt` | pip | 9 | |
| `ai-services/federated-learning/requirements.txt` | pip | 2 | |
| `services/dicom-ingestion-go/go.mod` | gomod | 2 | |
| `services/edge-ai-preprocessor/go.mod` | gomod | 2 | |
| `ai-services/metacognition`, `vlm-report` | pip | 0 | |

**Caveat:** Six ML targets report exactly 50 each. That looks like a shared base-dependency set, or a display cap in Trivy's table output. Verify with `trivy fs --format json` before sizing the work.

## Root causes

1. **Pinned ML runtime dependencies** (torch/onnxruntime/pillow-class packages) are old across the ML services. Upgrading them can change model numerics and ONNX export behaviour, so each bump needs the model test suites to pass.
2. **Two lockfiles for one backend.** `backend/` has both `package-lock.json` and `yarn.lock`, so audits and installs can disagree. One should be removed.
3. **Unclear deployment status** for `mobile/`, `enterprise-pdf/` and `docs-tools/`. If they are not shipped, they should be excluded from the scan rather than counted as runtime risk.

## Plan (in order)

1. **Confirm scope** — inventory which directories ship in images (Dockerfile `COPY` lines) and which are tooling. Exclude non-shipping paths from the scan with a documented `trivy.yaml` skip list.
2. **Backend** — remove the redundant lockfile (keep the one that matches `npm ci`/`yarn install` in the Dockerfile), then run `npm audit fix` / `yarn upgrade <pkg>` for direct dependencies only, with backend tests.
3. **Frontend** — direct-dependency bumps with `npm run build`, `vitest`, and a browser smoke test.
4. **Go services** — bump the two `go.mod` entries; `go test ./...`.
5. **ML services** — one service at a time (triage first), bumping the runtime; each must pass its model test suite and the live contract test before merge. Do not bulk-upgrade all six at once.
6. **Re-enable enforcement** — when the shipped-scope baseline is zero, set `exit-code: 1` in `deploy.yml`. Any residual accepted risk goes in `.trivyignore` with an owner and an expiry date.

## Decisions needed

- Whether `mobile/` and `enterprise-pdf/` are shipped to users. This changes their priority from high to low.
- Owner and review cadence for the `.trivyignore` exceptions file.

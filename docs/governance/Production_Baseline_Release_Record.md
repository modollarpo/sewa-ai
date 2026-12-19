# SEWA XAI — Production Baseline Release Record

**Document status:** Working release record. Not a signed release authorisation, not a clinical validation report, and not proof of regulatory approval.  
**Prepared:** 2026-12-18  
**Repository baseline:** branch `main`, commit `6b5d472c9d8491d8f3f2af2f75db7467bc8a78d9`  
**Marking:** **FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.**

---

## 1. Purpose

This record captures the reproducible baseline for the current SEWA XAI production/release candidate state. It distinguishes directly verified live observations from repository-reported facts and unresolved evidence gaps.

No release commit, tag, submission package, or deployment action is authorised by this document.

---

## 2. Snapshot metadata

| Field | Value |
|---|---|
| Preparation date | 2026-12-18 |
| Git branch | `main` |
| Git HEAD | `6b5d472c9d8491d8f3f2af2f75db7467bc8a78d9` |
| Short HEAD | `6b5d472` |
| Working tree | Not clean; multiple modified/untracked files exist |
| Production health base URL | `https://api.sewaxai.health` |
| Live snapshot method | Public HTTPS `GET` requests during preparation |
| Clinical status | Not validated; `not_for_clinical_use=true` in reported triage runtime |

Current HEAD includes the worklist commit `6b5d472`. The earlier production-hardening rollout recorded in `AGENTS.md` is anchored at `52cf4ef`. These are not automatically the same deployed image set; deployed tags/digests must be captured from AKS/ACR.

---

## 3. Live snapshots verified now

### 3.1 Public backend health

`GET https://api.sewaxai.health/health`

```json
{
  "status": "healthy",
  "version": "2.4.1",
  "timestamp": "2026-12-18T14:22:47.179Z",
  "services": {
    "database": true,
    "redis": true,
    "triage_ai": true,
    "socket": 0
  }
}
```

### 3.2 Service inventory

`GET https://api.sewaxai.health/api/v1/status/services`

Timestamp: `2026-12-18T14:23:25.258Z`.

Reported operational services: API, Triage Engine, Uncertainty Engine, VLM Report Generator, Metacognition Engine, Explainability (XAI), Pathology Engine, Mammography Engine, Retinal Engine, Federated Learning Orchestrator, Continuous Learning Engine, FHIR R4 Interface, PostgreSQL and Redis.

### 3.3 AI health proxy

| Endpoint | Result | Timestamp |
|---|---|---|
| `/api/v1/ai/triage/health` | `status: healthy`, `engine: triage`, `mode: cpu`, `version: 2.4.1` | `2026-12-18T14:23:39.597Z` |
| `/api/v1/ai/mammography/health` | `status: healthy`, `engine: mammography`, `mode: cpu`, `version: 1.0.0` | `2026-12-18T14:23:39.600Z` |
| `/api/v1/ai/retinal/health` | `status: healthy`, `engine: retinal`, `mode: cpu`, `version: 1.0.0` | `2026-12-18T14:23:39.690Z` |

**Limitation:** the backend proxy exposes only summary health fields. The detailed triage safety state was captured directly from the triage pod and is archived in `production_baseline_2026-12-18.json`; the proxy snapshot above remains summary-only.

---

## 4. Runtime safety posture

### 4.1 Verified from live triage pod on 2026-12-18

Captured directly from `sewa-triage-b57bfdcfc-7qhc7` via `/health` and the mounted Azure `models` share. Raw evidence: [`../evidence/production_baseline_2026-12-18.json`](../evidence/production_baseline_2026-12-18.json).

| Field | Verified value |
|---|---|
| Backend | `onnx-fp32-cpu` |
| Model path | `/models/triage_v2.4.1_emb.onnx` |
| Embedding output / dimension | `embedding` / `1280` |
| `feature_extractor.status` | `ready` |
| `demo_mode` | `false` |
| `model_loaded` | `true` |
| `rmd_active` | `true` |
| `conformal_calibrated` | `true` |
| `conformal_threshold` | `0.0298` (v2a1 operational reference; not v3-locked) |
| `adabn_active` | `false` |
| `adabn_profile.profile_key` | `default__default` |
| `adabn_profile.n_samples_seen` | `0` |
| `head_only_mc.status` | `checkpoint_missing` |
| `head_only_mc.checkpoint` | `/models/triage_v2.4.1.pt` (absent) |
| `v3_lock.exists` | `false` |
| `v3_lock.status` | `unlocked` |
| `v3_lock.reason` | `no_lock_manifest` |
| `safety_degraded` | `true` |
| `deployment_readiness.shadow_mode_runtime_ready` | `false` |
| `deployment_readiness.v3_locked_routing_ready` | `false` |
| `not_for_clinical_use` | `true` |

The live pod latency stats at capture were `p50=7.5ms`, `p95=56.7ms`, `p99=66.5ms`, `count=5`. This is service-level smoke latency, not a Gate 2A `N>=500` cohort latency result.

### 4.2 Code-level guarantees verified in repository

| Guarantee | Source |
|---|---|
| Missing/pending/invalid v3 lock blocks routing | `ai-services/triage/main.py`, `/triage/study-v3-locked`; archived response in [`../evidence/locked_endpoint_2026-12-18/`](../evidence/locked_endpoint_2026-12-18/README.md) |
| Locked endpoint returns `auto_clear: false` and `route_to_review: true` on block | `ai-services/triage/main.py`; archived response in [`../evidence/locked_endpoint_2026-12-18/`](../evidence/locked_endpoint_2026-12-18/README.md) |
| Prototype endpoint is explicitly not for routing | `/triage/study-prototype` docstring and response labels |
| `FAIL_CLOSED_ON_MISSING_MODEL: "true"` in deployment config | `azure/k8s/configmap.yaml` |
| Triage refuses demo start when fail-closed enabled and no real model is present | `ai-services/triage/main.py` |
| Triage refuses start when safety modules fail to import under fail-closed | `ai-services/triage/main.py` |

### 4.3 Test evidence verified now

| Command | Result |
|---|---|
| `python -m pytest ai-services/triage/tests -q` | **50 passed, 3 warnings** |
| `python -m pytest ai-services/triage/tests/test_gate_v3_calibration_lock.py -q` | **3 passed, 1 warning** |
| `npm --prefix backend test -- --runInBand src/__tests__/hl7MllpRouting.test.ts src/__tests__/pacsService.test.ts src/__tests__/fhirSyncWorker.test.ts` | exit `0`, **3 suites / 6 tests passed**; log archived in [`../evidence/integration_tests_2026-12-18/`](../evidence/integration_tests_2026-12-18/README.md) |

Warnings are from third-party `pythonjsonlogger` deprecation and legacy TorchScript-based ONNX export paths. The backend test output contains ANSI colour codes captured verbatim from the terminal.

---

## 5. Model and calibration identity

### 5.1 Production artefacts verified from the mounted Azure `models` share

Computed with `sha256sum` inside `sewa-triage-b57bfdcfc-7qhc7` on 2026-12-18:

| Live path | Bytes | SHA-256 | Notes |
|---|---:|---|---|
| `/models/triage_v2.4.1_emb.onnx` | 18,674,750 | `43f610c9463f2516d3aedf61ad467a892efbac6c852fd622754a2b386d1b11a2` | Active registry artefact; ONNX outputs `logits[0,14]` and `embedding[0,1280]`; opset 17 |
| `/models/triage_v2.4.1.onnx` | 6,021,306 | `7fc5f6c905a8071d510487df6c3dd17144f00c97a139113dd0e668eb0f501fc9` | Flat FP32 fallback; ONNX output `logits[0,10]`; opset 13 |
| `/models/calibration/site_calibration.json` | 683 | `6b61c2648cad412ad880895067e79bd1c25ce43387bbedc425fd94b5b1dff6f7` | `feature_dim=1280`, `rmd_fitted=true`, `conformal_calibrated=true` |
| `/models/calibration/ood_reference.npz` | 19,693,852 | `355545d300dc5058a6c382c6149d559c81aba486b7b29f1201d8016b5bab22ac` | RMD reference present |
| `/models/registry/model_registry.json` | 897 | `a95e4ef52ca5b167098c4536eb26740161648e562b183071030a1cf560c0e256` | `active_version=v2.4.1`, `backend=onnx-fp32-cpu`, `artifact=triage_v2.4.1_emb.onnx`, `feature_dim=1280` |
| `/models/calibration/gate_v3_lock.json` | — | — | Absent; lock remains `unlocked` / `no_lock_manifest` |

Local correspondence:

- `scratch/onnx_build/triage_v2.4.1_emb.onnx` already matched the live embedding artefact.
- `scratch/onnx_build/triage_v2.4.1.onnx` was a stale copy of the embedding artefact. It has been replaced from the live share and now matches SHA-256 `7fc5f6...501fc9`.
- Local `site_calibration.json` and `ood_reference.npz` hashes match the live share.

### 5.2 Evidence issue — resolved

The earlier discrepancy was a **local scratch-cache problem**, not a production artefact error. The live 1280-d embedding model is a distinct ONNX graph with a named `embedding[0,1280]` output. The flat production model is a separate 6,021,306-byte graph with `logits[0,10]`.

No production model replacement was performed. Only the stale local scratch copy of the flat ONNX was corrected from the mounted share.

### 5.3 Remaining artefact fields

| Field | Status |
|---|---|
| Active ONNX filename/path | `/models/triage_v2.4.1_emb.onnx` |
| Active ONNX SHA-256 | `43f610c9463f2516d3aedf61ad467a892efbac6c852fd622754a2b386d1b11a2` |
| Named `embedding` output proof | Verified by ONNX and ONNX Runtime graph inspection |
| Deployed embedding dimension | `1280`, verified by graph and live `/health` |
| Calibration artefact hashes | Verified from live share |
| Registry content | Verified: `onnx-fp32-cpu`, `feature_dim=1280`, active artefact `triage_v2.4.1_emb.onnx` |
| Deployed `gate_v3_lock.json` | Absent / not locked |
| Head-only MC checkpoint | `/models/triage_v2.4.1.pt` absent; `head_only_mc=checkpoint_missing` |
| ACR image tags | Verified as `main-6b5d472c`; six deployments were subsequently digest-pinned with approval |
| ACR OCI index digest (triage tag) | `sha256:b1fd378bf5051920e66c9f3da67e3296509a3383258b4e25f335b752806e6d8d` |
| Kubernetes running imageIDs | Captured per pod in `production_baseline_2026-12-18.json` |
| Full ACR index digest set | **Done** — all 11 application tags captured |
| Image-identity reconciliation | **Done** — all 24 pods run the same amd64 application manifest as their ACR tag digest |

---

## 6. Deployment identity

Verified from `kubectl --context sewa-ai-prod-eu-aks -n sewa-ai get deploy -o custom-columns=...` on 2026-12-18:

| Component | Verified image reference (post-remediation) | ACR index digest |
|---|---|---|
| `sewa-backend` | `sewaaieuprodacr.azurecr.io/sewa-backend:main-6b5d472c` | `sha256:de1ecb8147de1878f815e59c923c228b7355ac651eb8f54a86b219c586d7f0db` |
| `sewa-frontend` | `sewaaieuprodacr.azurecr.io/sewa-frontend@sha256:833f26461366a6f159e020f15c88919ef55ec4e52e741eeb4635282eb41a9325` | `sha256:833f26461366a6f159e020f15c88919ef55ec4e52e741eeb4635282eb41a9325` |
| `sewa-triage` | `sewaaieuprodacr.azurecr.io/sewa-ai-triage@sha256:b1fd378bf5051920e66c9f3da67e3296509a3383258b4e25f335b752806e6d8d` | `sha256:b1fd378bf5051920e66c9f3da67e3296509a3383258b4e25f335b752806e6d8d` |
| `sewa-mammography` | `sewaaieuprodacr.azurecr.io/sewa-ai-mammography@sha256:81178f8f8fc29f0110ae865a3d76f1cefde4191b879d5d3f2eb0e69b914a706d` | `sha256:81178f8f8fc29f0110ae865a3d76f1cefde4191b879d5d3f2eb0e69b914a706d` |
| `sewa-retinal` | `sewaaieuprodacr.azurecr.io/sewa-ai-retinal:main-6b5d472c` | `sha256:7ffff37548d80ff80cce0a1be83d7a6b43bd3432465f06a7f2e08e001c723460` |
| `sewa-pathology` | `sewaaieuprodacr.azurecr.io/sewa-ai-pathology:main-6b5d472c` | `sha256:49ef37e73074f41a75e7b782958f47dc40670d27e2447da3daa96fe6986f4f21` |
| `sewa-uncertainty` | `sewaaieuprodacr.azurecr.io/sewa-ai-uncertainty@sha256:bfc5cb9502e7673210653e3286ed3d6c908a489736415e1f3f7cc9a9fc75d05a` | `sha256:bfc5cb9502e7673210653e3286ed3d6c908a489736415e1f3f7cc9a9fc75d05a` |
| `sewa-vlm-report` | `sewaaieuprodacr.azurecr.io/sewa-ai-vlm-report@sha256:69058afe3b5783037dd5f1db3d5f7efe2825a985800cecd40e6ba07205af20b4` | `sha256:69058afe3b5783037dd5f1db3d5f7efe2825a985800cecd40e6ba07205af20b4` |
| `sewa-metacognition` | `sewaaieuprodacr.azurecr.io/sewa-ai-metacognition@sha256:61d1bdcc7e52781084f0460b194f7ad99238a6ebc597e12bb3711d4eaa197bce` | `sha256:61d1bdcc7e52781084f0460b194f7ad99238a6ebc597e12bb3711d4eaa197bce` |
| `sewa-federated` | `sewaaieuprodacr.azurecr.io/sewa-ai-federated:main-6b5d472c` | `sha256:36e75c56e5319ccf8fac370dcd5b34735f7db780f5c137d79e4dd6df68090b9f` |
| `sewa-continuous` | `sewaaieuprodacr.azurecr.io/sewa-ai-continuous:main-6b5d472c` | `sha256:99dd3c127cdfd9363e35479f62b77ea1e4e4505e1d57fa5b0dcc9448c165f9e5` |

All application pods were `READY=true` at capture. `sewa-redis` runs `redis:7-alpine`. The earlier work-state reference to `52cf4ef` remains historical; the verified live tag set is `main-6b5d472c`.

**Approved remediation (2026-12-18):** six deployments (`sewa-frontend`, `sewa-mammography`, `sewa-metacognition`, `sewa-triage`, `sewa-uncertainty`, `sewa-vlm-report`) were updated to digest-pinned image references and all six rollouts completed successfully. A pre-change deployment YAML backup is archived at `C:\Users\USER\AppData\Local\Temp\opencode\azure-models-evidence\pre_digest_pin_deployments.yaml`. No git commit or source change was made.

ACR index digests were captured for all 11 application tags, and Kubernetes per-pod `imageID` digests were captured. Five services matched the ACR index digest directly. Six services reported a different OCI index digest as the runtime `imageID`; inspection showed those index digests differ only in their attestation-manifest entry while referencing the **same amd64/linux application image manifest**. All 24 running application pods were verified to resolve to the same amd64 application manifest as their ACR tag digest (`24/24`; no application code drift). The release-identity finding is therefore **resolved as a digest-class/attestation artifact**, with the evidence archived in `production_baseline_2026-12-18.json`.

The triage tag resolves in ACR to an OCI image index (`sha256:b1fd378b...e6d8d`) with an amd64 image manifest (`sha256:d460b2f9...2b5d`) and one `unknown` attestation-manifest reference (`sha256:1602b290...4e7`). ACR index digests and Kubernetes `imageID` digests are not directly comparable without resolving the underlying amd64 manifest.

Post-rollout health was re-verified: backend `/health` healthy (`version: 2.4.1`), 14 operational services, and triage/mammography/retinal health proxies all healthy.

Release naming rule: use immutable `${IMAGE_NAME}:${GITHUB_SHA}` or digest-pinned references. Do not use `:latest` for production evidence.

---

## 7. Configuration and documentation drift

| Item | Observation | Required action / status |
|---|---|---|
| zure/k8s/configmap.yaml comment | The stale comment said 	riage_v2.4.1.onnx was 6.0 MB and calibration/ was empty. | **Corrected locally on 2026-12-18** after live share verification. Operational flag FAIL_CLOSED_ON_MISSING_MODEL: "true" is unchanged. No deployment action taken for this comment-only change. |
| Local ONNX cache | The flat local ONNX was a stale duplicate of the embedding model. | **Resolved.** Replaced from the live share; local flat hash now matches production. |
| Detailed triage /health | Public backend proxy does not expose detailed safety fields. | **Captured.** Exact pod /health response is archived in production_baseline_2026-12-18.json. |
| Gate lock | Template is pending; no signed manifest. | Keep /triage/study-v3-locked fail-closed until valid signed lock exists. |
| Image identity | ACR index digests captured for all 11 app tags; per-pod Kubernetes imageIDs captured. 6 deployments digest-pinned with approval; all rollouts completed. | **Resolved.** All 24 pods resolve to the same amd64 application manifest as the ACR tag; differing index digests are attestation artifacts, not code drift. Evidence archived. |
| CI/CD + integration evidence | CI green runs and backend integration tests were not archived at pack creation. | **Archived 2026-12-19.** CI runs 50091533643/50091533562 (HEAD 6b5d472c) and backend MLLP/STOW-RS/FHIR retry tests archived in docs/evidence/. Shadow MLLP ACK and Orthanc STOW-RS archived before namespace cleanup. Live-prod locked-endpoint fail-closed response archived. |
| Production UI capture | Production intentionally has no test/demo user accounts pre-commercial (prod DB: specialists tenant only, 0 users). No live-prod UI fail-closed screenshot was captured and no production auth data was mutated. | Do not create prod test users. Runtime fail-closed evidence is archived live-prod locked-endpoint response (docs/evidence/locked_endpoint_2026-12-18/live_prod_study_v3_locked_blocked_response.json). Any future UI capture must use an explicitly approved local/isolated test environment. |
| sewa-shadow namespace | Shadow MLLP/STOW-RS evidence was needed before cleanup. | **Deleted 2026-12-19** with explicit approval after evidence was hash-manifested. Do not recreate unless new shadow evidence is needed; shadow evidence is not Trust EHR/PACS evidence. |

---

## 8. Baseline freeze checklist

| Item | Status |
|---|---|
| Resolve local dirty tree and decide commit/tag strategy | Open |
| Capture full live triage pod `/health` JSON | **Done** — `production_baseline_2026-12-18.json` |
| Capture AKS image tags and running imageIDs | **Done** — `production_baseline_2026-12-18.json` |
| Capture ACR index digests for every application tag | **Done** — 11/11 application tags captured |
| Reconcile image identity across ACR index digest and Kubernetes imageIDs | **Done** — 24/24 pods share the same amd64 application manifest as the ACR tag; attestation index differences documented |
| Capture Azure `models` share model/calibration hashes | **Done** — `production_baseline_2026-12-18.json` |
| Reconcile local ONNX cache hash discrepancy | **Done** |
| Update stale ConfigMap comment after verification | **Done locally**; not deployed |
| Archive CI/CD run IDs and green logs | **Done** — runs `50091533643` and `50091533562` in `../evidence/ci_green_2026-12-18/` |
| Archive MLLP ACK and DICOM STOW-RS integration evidence | **Done (shadow + automated tests)** — `../evidence/integration_tests_2026-12-18/` and `../evidence/shadow_integration_2026-12-18/` (real compiled backend MLLP `MSA|AA` and Orthanc STOW-RS HTTP 200). Live Trust EHR/PACS evidence remains open. |
| Archive locked-endpoint block response | **Done** — `../evidence/locked_endpoint_2026-12-18/` |
| Confirm `auto_clear=false` and consultant sign-off requirement in runtime and UI | **Partial** — archived fail-closed response and tests; UI verification remains Open |
| Sign release record | `TO BE APPOINTED` |

---

## 9. Sign-off

| Role | Name | Date | Signature |
|---|---|---|---|
| Technical release owner | `TO BE APPOINTED` | `TBD` | `TBD` |
| Clinical safety officer | `TO BE APPOINTED` | `TBD` | `TBD` |
| Independent reviewer | `TO BE APPOINTED` | `TBD` | `TBD` |
| Sponsor | `TO BE APPOINTED` | `TBD` | `TBD` |

Until signed, this document is a working baseline record only. It does not authorise clinical use, study activation, v3 routing, or autonomous clearance.

Every artifact retains: **FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.**

# CI/CD green-run evidence — 2026-12-18

FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.

Archived from GitHub Actions for repository `modollarpo/sewa-ai`, both runs at repository HEAD `6b5d472c9d8491d8f3f2af2f75db7467bc8a78d9`:

| Run ID | Workflow | Conclusion | URL |
|---|---|---|---|
| `50091533643` | SEWA AI CI/CD Pipeline | `success` | https://github.com/modollarpo/sewa-ai/actions/runs/50091533643 |
| `50091533562` | SEWA AI — CI/CD Pipeline | `success` | https://github.com/modollarpo/sewa-ai/actions/runs/50091533562 |

Files:

- `run_<id>.json` — run metadata from `gh run view`.
- `run_<id>.jobs.jsonl` — job-level status/conclusion records from `gh api`.
- `run_<id>.log` — full GitHub Actions log from `gh run view --log`.

Job-level results: run `50091533643` has 7/7 jobs with conclusion `success`; run `50091533562` has 25/28 `success` and 3 `skipped` jobs (`Deploy to Production (GCP GKE)`, `Deploy to Production (AWS EKS)`, `Deploy to Staging (AKS)`). No archived job has conclusion `failure` or `cancelled`.

The archived logs are an evidence copy only; they do not replace GitHub as the authoritative source. A local secret-pattern scan for common token/private-key shapes and the known database password returned zero hits before archival.

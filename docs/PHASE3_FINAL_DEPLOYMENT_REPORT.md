# Phase 3 Final Deployment Report (Post #6)

- **Project:** POC-32 — Air Quality Heatmap
- **Repository:** `https://github.com/shithinps/POC-32-AirQualityHeatmap-shithinps-Phase3`
- **Verified Deployment Commit:** `a8efc1acdc24dd0b582f84dc20f4eb3f8d8c2617` (`main`)
- **Report Timestamp:** `2026-12-18T03:07:47Z`
- **Data / Method Versions:** `data_version=1.0.0`, `method_version=1.0.0` (`generated_at=2026-12-18T02:46:33Z`)

## Deployed Services (Render)

| Service | Host & Runtime | Root Directory | Public URL | Status |
|---|---|---|---|---|
| `poc32-backend` | Render Web Service (Docker, `python:3.11-slim`, Free tier, Oregon) | repo root | `https://poc32-backend.onrender.com` | Live (verified HTTP 200) |
| `poc32-frontend` | Render Web Service (Docker, `node:20-alpine`, Free tier, Oregon) | `frontend/` | `https://poc32-frontend.onrender.com` | Live (verified HTTP 200) |

*Note: Duplicate Phase 2 service `poc32-frontend-shithinps` was left disconnected from Phase 3 and is not part of the active deployment pair.*

## Pre-Deployment Remediation Completed (`a8efc1a`)

1. Converted `requirements.txt` from UTF-16 (with null bytes) to clean UTF-8 (`26` pinned packages).
2. Stripped UTF-8 BOMs from `docker-compose.yml` and `frontend/.dockerignore`.
3. Tightened root `.dockerignore` to exclude `.env`, `.env.*`, `.git`, `__pycache__`, `repomix*`, `tests`, `final-evidence`, and temp files.
4. Added `.env`, `.env.local`, `.env.*.local`, `**/__pycache__/`, `*.pyc`, `*.pyo`, and temp globs to `.gitignore`; untracked `.env` and `29` cached `.pyc` files while preserving the local `.env` file on disk.
5. Added committed non-secret templates `.env.example` and `frontend/.env.example` (allowing `!.env.example` in `frontend/.gitignore`).
6. Updated backend `Dockerfile` to generate `data/air_quality_stations.json` only if missing and start FastAPI with `exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}`.
7. Verified `data/air_quality_stations.json` matches the canonical snapshot (`1,800` stations, mean PM2.5 `78.7 ug_m3`) before committing.

## Local Docker Build & Container Isolation Proof

Source log: `final-evidence/13-deployment/docker_build_and_smoke.txt`

- `poc32-backend-test:latest`: built `rc=0`, size `440MB`
- `poc32-frontend-test:latest`: built `rc=0`, size `894MB`
- Backend smoke test (`:8011` mapped to `:8000`): HTTP `200` on `/api/health`, `/api/stats`, `/api/intelligence/summary`, `/api/assistant/health`, and `/api/assistant/suggestions`
- Secret isolation check: `.env in container => CLEAN`

## Live Render Verification Summary

Source log: `final-evidence/13-deployment/live_render_probe.txt`

| Check | Endpoint / Target | Result |
|---|---|---|
| Operational Health | `GET https://poc32-backend.onrender.com/api/health` | HTTP `200` (`status: ok`) |
| Operational Stats | `GET https://poc32-backend.onrender.com/api/stats` | HTTP `200` (`1,800` stations, `avg_pm25: 78.7`) |
| GeoJSON Feed | `GET https://poc32-backend.onrender.com/api/geojson` | HTTP `200` (`1,800` features) |
| Intelligence Summary | `GET https://poc32-backend.onrender.com/api/intelligence/summary` | HTTP `200` (`data_version: 1.0.0`, `method_version: 1.0.0`) |
| Intelligence Results | `GET https://poc32-backend.onrender.com/api/intelligence/results` | HTTP `200` (`45` structured results) |
| Assistant Health | `GET https://poc32-backend.onrender.com/api/assistant/health` | HTTP `200` (`mode: A`, `llm_enabled: false`) |
| Assistant Suggestions | `GET https://poc32-backend.onrender.com/api/assistant/suggestions` | HTTP `200` (`is_stale: false`) |
| Assistant Grounded Query | `POST https://poc32-backend.onrender.com/api/assistant/query` | HTTP `200` (`status: answered`, `#1 Egypt 154.55 ug_m3`, ref `RES-0001`) |
| Assistant Injection Refusal | `POST https://poc32-backend.onrender.com/api/assistant/query` | HTTP `200` (`status: unsafe`, retrieval skipped) |
| OpenAPI Routes | `GET https://poc32-backend.onrender.com/openapi.json` | `13` routes registered |
| Frontend Home | `GET https://poc32-frontend.onrender.com/` | HTTP `200`, `ERROR_MARKER=False` |
| Data Intelligence Page | `GET https://poc32-frontend.onrender.com/data-intelligence` | HTTP `200`, `ERROR_MARKER=False` |
| Client JS Bundle Scan | `9/9` JS chunks checked | `poc32-backend.onrender.com` in 2 chunks; `localhost:8000` leaks: `none`; secret hits: `none` |

## Environment Configuration & Security Posture

- Full key-name inventory: `final-evidence/13-deployment/env_config_inventory.txt`
- No secret values are committed in tracked files or baked into client JS / Docker images.
- Render Free instances spin down when idle; initial cold-start latency can exceed 50 seconds.
- **Action reminder:** Because `.env` was historically committed in baseline commit `7dc774a` before being untracked in `a8efc1a`, rotate `OCM_API_KEY` on OpenChargeMap if that credential remains active.

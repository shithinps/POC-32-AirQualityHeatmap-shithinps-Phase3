# POC-32: Air Quality Heatmap & Data Intelligence Platform

Interactive global air quality monitoring dashboard with a **FastAPI** backend, **Next.js (TypeScript) + MapLibre GL** frontend, governed **canonical synthetic dataset**, validated **Track A — Comparative Intelligence** API, and a **Mode A Deterministic Guided Data Assistant** (`llm_enabled=false`).

> **Synthetic Data Notice:** All **1,800 monitoring station records** are synthetic (`is_synthetic=true`, `data_version=1.0.0`, single cross-sectional snapshot `observed_at=2026-12-13T00:00:00Z`). Outputs support comparative benchmarking only and must not be interpreted as live environmental measurements or public-health advisories.

---

## Live Deployment (Render)

| Component | Service | Public URL |
|---|---|---|
| **Frontend (Next.js)** | `poc32-frontend` | https://poc32-frontend.onrender.com |
| **Data Intelligence & Assistant** | `poc32-frontend` | https://poc32-frontend.onrender.com/data-intelligence |
| **Backend API (FastAPI)** | `poc32-backend` | https://poc32-backend.onrender.com |
| **API Health** | `poc32-backend` | https://poc32-backend.onrender.com/api/health |
| **Assistant Health** | `poc32-backend` | https://poc32-backend.onrender.com/api/assistant/health |

*Note: Render free-tier instances spin down after inactivity, so the first request after idle time can take ~50+ seconds while waking up.*

---

## Architecture & Phase 3 Scope

| Layer | Implementation | Key Artifacts |
|---|---|---|
| **Operational Map (`/`)** | MapLibre GL heatmap, country filter (14 countries / 20 cities), summary stats, CSV export | `frontend/app/page.tsx`, `frontend/components/MapStage.tsx`, `main.py` |
| **Canonical Data Foundation** | 1,800 rows × 20 columns (`data_version=1.0.0`), 0 blocking quality issues | `data/manifest.json`, `data/canonical/intelligence_data.csv`, `data/published/intelligence_data.json` |
| **Analytical Track (Track A)** | Comparative PM2.5 intelligence across 14 countries, 20 cities, 5 populated AQI tiers (`45` structured results, `method_version=1.0.0`) | `data-science/outputs/intelligence_results.json`, `data-science/outputs/intelligence_summary.json` |
| **Intelligence API** | Read-only FastAPI router serving metadata, summary, results, result detail, and breakdowns | `backend/intelligence/routes.py` |
| **Data Intelligence UI (`/data-intelligence`)** | Summary cards, Track A tabs, search/filter table, Evidence & Provenance Drawer, Methodology & Limitations panels | `frontend/app/data-intelligence/`, `frontend/services/intelligenceService.ts` |
| **Data Assistant (Mode A)** | Deterministic guided assistant (`llm_enabled=false`), 9 approved intents, evidence references, prompt-injection & scope guards | `backend/assistant/routes.py`, `assistant/`, `frontend/services/assistantService.ts` |

### Key API Endpoints
- **Operational:** `GET /api/health`, `GET /api/stats`, `GET /api/stations`, `GET /api/geojson`
- **Intelligence (read-only):** `GET /api/intelligence/health`, `GET /api/intelligence/metadata`, `GET /api/intelligence/summary`, `GET /api/intelligence/results`, `GET /api/intelligence/results/{result_id}`, `GET /api/intelligence/breakdowns`
- **Assistant (read-only / guided):** `GET /api/assistant/health`, `GET /api/assistant/suggestions`, `POST /api/assistant/query` (JSON body: `{"question": "..."}`)

---

## Local Setup

### Prerequisites
- Python 3.11+ (Docker backend uses `python:3.11-slim`; tested locally on Python 3.14.6)
- Node.js 20+ (Docker frontend uses `node:20-alpine`; tested locally on Node v24.19.0)
- Optional: Docker Desktop & Google Chrome (for Selenium E2E)

### Environment Variables
Copy the committed templates (no secrets required to run Phase 3 features):
- Root: `.env.example` → `.env`
- Frontend: `frontend/.env.example` → `frontend/.env.local` (set `NEXT_PUBLIC_API_URL=http://localhost:8000` for local backend)

### Run Backend
```bash
pip install -r requirements.txt
if [ ! -f data/air_quality_stations.json ]; then python fetch_air_quality.py; fi
uvicorn main:app --host 0.0.0.0 --port 8000
```

### Run Frontend
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:3000` (Operational View) and `http://localhost:3000/data-intelligence` (Track A Intelligence & Assistant).

### Run with Docker
```bash
docker compose up --build
```
*(Backend exposes `:8000`; frontend exposes `:3000`. `.env` is excluded from images via `.dockerignore`.)*

---

## Validation & Test Commands

```bash
# Canonical data & quality validation
python scripts/data_pipeline/validate_data.py
python data-science/scripts/assess_data_quality.py

# Analytical Track A pipeline & validation
python data-science/scripts/run_analytical_track.py
python data-science/scripts/validate_analytical_track.py
python data-science/scripts/export_intelligence_results.py

# Automated test suites (requires pytest)
pip install pytest
python -m pytest tests/intelligence-contract/test_contract.py tests/intelligence-api/test_api.py tests/intelligence-ui/test_ui_contract.py tests/regression/test_operational_regression.py tests/assistant-unit/test_assistant_unit.py tests/assistant-grounding/test_assistant_grounding.py tests/assistant-safety/test_assistant_safety.py tests/assistant-api/test_assistant_api.py tests/assistant-ui/test_assistant_ui_contract.py -v

# Frontend TypeScript check
cd frontend && npx tsc --noEmit

# Live Selenium E2E (Chrome required)
APP_BASE_URL=https://poc32-frontend.onrender.com python tests/selenium/test_e2e_intelligence.py
APP_BASE_URL=https://poc32-frontend.onrender.com python tests/selenium/test_e2e_assistant.py
```

---

## Latest Verification Snapshot (Post #6)

- **Canonical Data Validation:** `PASS` (1,800 rows, 20 cols, `2.5875 MB` total `/data`)
- **Data Quality Assessment:** `PASS` (`0` blocking issues, source sample parity `True`)
- **Analytical Validation:** `PASS` (`45` results, baseline mean `78.7 ug_m3`, Spearman mean vs median `1.0`)
- **Assistant Grounding Evaluation:** `40/40` cases (`20/20` intent, `20/20` numeric fidelity, `15/15` unsupported handling, `5/5` injection resistance)
- **Automated Tests:** `9/9` pytest suites passed (`38` tests), `tsc --noEmit` `0` errors
- **Live Selenium E2E:** `2/2` suites passed (`0` severe browser console logs)

---

## Phase 3 Certification Documentation & Evidence

- **Final Deployment Report:** `docs/PHASE3_FINAL_DEPLOYMENT_REPORT.md`
- **Final Validation Report:** `docs/PHASE3_FINAL_VALIDATION_REPORT.md`
- **Release Manifest & Handover:** `docs/PHASE3_RELEASE_MANIFEST.md`
- **Evidence Pack Index:** `final-evidence/EVIDENCE_INDEX.md`
- **Historical Reports (Posts #1–#5):** See `docs/` (29 prior phase documents covering data mapping, quality, representativeness, Track A methodology/validation, API/UI contracts, assistant suitability/grounding/UAT, and operational regression).

---

## Known Limitations & Operational Notes

- **Synthetic cross-sectional snapshot:** No real-world telemetry, longitudinal time series, forecasting, co-pollutants (`PM10`, `NO2`, `O3`, `SO2`, `CO`), or meteorological covariates in the canonical dataset.
- **Unequal sample sizes:** India accounts for `445` stations (`24.72%`) across 7 cities vs single-city countries (`79–100`), shifting the record-weighted global mean (`78.7 ug_m3`) by `+9.21 ug_m3` above the equal-weighted 14-country mean (`69.49 ug_m3`).
- **Mobile horizontal scroll:** At `390×844` viewport width, live Selenium reported `scrollWidth=512` (horizontal overflow on narrow mobile screens); desktop (`1440×900`) renders cleanly.
- **ESLint package:** `frontend/eslint.config.mjs` is present, but `eslint` is not installed in `frontend/package.json` `devDependencies` (TypeScript verification uses `npx tsc --noEmit`).
- **Legacy EV scripts & `.env` history:** `download_ev_dataset.py`, `fetch_data.py`, and `global_count.py` remain from the original baseline and are not used by POC-32 Phase 3. `.env` was historically committed in `7dc774a` and untracked in `a8efc1a`; rotate `OCM_API_KEY` on OpenChargeMap if that credential remains active.

# Data Intelligence UAT Report
- **Project:** POC-32 — Air Quality Heatmap | **Route:** `/data-intelligence` | **Track:** Track A — Comparative Intelligence
- **Versions:** `data_version=1.0.0`, `method_version=1.0.0`, `generated_at=2026-12-17T02:23:38Z`

| Test | Expected Result | Actual Result | Status | Evidence |
| --- | --- | --- | --- | --- |
| Route access | `/data-intelligence` opens via Topbar | Opened cleanly; `freshness-badge` rendered `v1.0.0` | PASS | `tests/selenium/test_e2e_intelligence.py`; `data_intelligence_desktop.png` (PRESENT) |
| Summary | 6 grounded KPI cards | 6 `summary-card` elements verified | PASS | `tests/selenium/test_e2e_intelligence.py`; `tests/intelligence-ui/test_ui_contract.py` (PASS) |
| Filters & Empty | Filtering and Clear Filters recovery work | Tested `egypt`, `zzz_no_match_xyz` empty state, reset | PASS | `tests/selenium/test_e2e_intelligence.py` |
| Primary view | Track A tabs render countries, cities, AQI (incl. absent `hazardous`), stations | `New Delhi`, `ABSENT`/`Hazardous`, `AQ-00801` verified | PASS | `tests/selenium/test_e2e_intelligence.py` |
| Evidence | Evidence values & limitation visible | `RES-0001` opened (`154.55` + limitation) | PASS | `evidence_panel_desktop.png` (PRESENT) |
| Methodology | Method, baseline, stability, versions visible | `methodology-panel` visible with `v1.0.0`/`v1.0.0` | PASS | `tests/selenium/test_e2e_intelligence.py` |
| Limitations | Synthetic warning & weak cases visible | `limitations-panel` visible (5 weak cases) | PASS | `tests/selenium/test_e2e_intelligence.py` |
| Error & Stale | Safe failure and stale detection | Verified via contract & API unit tests | PASS | `tests/intelligence-contract/test_contract.py`; `tests/intelligence-api/test_api.py` |
| Mobile | Responsive layout captured at `390x844` | Mobile screenshot captured | PASS | `data_intelligence_mobile.png` (PRESENT) |
| Regression | `/` operational page remains functional | Country filter + return navigation passed | PASS | `tests/regression/test_operational_regression.py`; `operational_desktop.png` (PRESENT) |

## Automated Summary
- Backend Contract + API + Regression: **13/13 PASS** (`0.550s`)
- UI Contract (`test_ui_contract.py`): **PASS**
- Selenium E2E (`test_e2e_intelligence.py`): **1/1 PASS** (`11.743s`)
- Next.js Build (`npm run build`): **PASS** (`106 kB` shared JS, 0 errors/warnings)
- Container Build (`docker compose build`): NOT APPLICABLE (not run in this session)

## GAP-P04-001 Resolution
- **Failing Assertion:** `test_no_canonical_csv_disputed_numbers_or_llm_in_di_ui` flagged forbidden token `intelligence_data.csv` in `frontend/components/data-intelligence/MethodologyPanel.tsx`.
- **Root Cause:** Static provenance label displayed the raw canonical CSV filename even though no CSV is fetched or loaded in the browser.
- **Fix:** Updated the label in `MethodologyPanel.tsx` to describe the approved canonical snapshot served via validated Post #3 JSON outputs, keeping the contract test unchanged.
- **Re-run Result:** `python -m unittest tests/intelligence-ui/test_ui_contract.py -v` - **3/3 PASS**.

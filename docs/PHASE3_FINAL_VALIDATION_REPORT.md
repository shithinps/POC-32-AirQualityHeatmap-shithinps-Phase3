# Phase 3 Final Validation Report (Post #6)

- **Project:** POC-32 — Air Quality Heatmap
- **Approved Track:** Track A — Comparative Intelligence
- **Approved Assistant Mode:** Mode A — Deterministic Guided Assistant (`llm_enabled=false`)
- **Versions:** `data_version=1.0.0`, `method_version=1.0.0`
- **Post #6 Analytical Rerun Timestamp:** `2026-12-18T02:46:33Z`
- **Report Generated:** `2026-12-18T03:07:47Z`

## 1. Data Foundation & Readiness Reruns (Posts #1–#2)

| Check | Script | Result | Evidence |
|---|---|---|---|
| Canonical Package Validation | `scripts/data_pipeline/validate_data.py` | `PASS` (`1,800` rows, `20` cols, `2.5875 MB`) | `final-evidence/03-data-foundation/validate_data_log.txt` |
| Canonical Profiling | `data-science/scripts/profile_canonical_data.py` | `RC=0` (Profile generated; non-blocking pandas timezone `UserWarning`) | `final-evidence/04-data-readiness/readiness_rerun_log.txt` |
| Data Quality Assessment | `data-science/scripts/assess_data_quality.py` | `PASS` (`0` blocking issues, source parity `True`) | `final-evidence/04-data-readiness/quality_assessment_rerun.txt` |
| Representativeness Assessment | `data-science/scripts/assess_representativeness.py` | `RC=0` (`14` countries, `20` cities, full-population retention) | `final-evidence/04-data-readiness/readiness_rerun_log.txt` |
| Analytical Readiness | `data-science/scripts/assess_analytical_readiness.py` | `DATA READY FOR ANALYTICAL TRACK DEVELOPMENT` | `final-evidence/04-data-readiness/analytical_readiness.json` |

*Fix applied during Post #6:* `data-science/scripts/assess_data_quality.py` previously referenced `df_sample["station_id"]`, causing a `KeyError` against `data/source-sample/source_sample.csv` (whose ID column is `id`). Patched to `df_sample["id"]` and made the markdown verdict use `{status}` dynamically; rerun exited `RC=0` with `PASS`.

## 2. Analytical Validation & Output Contract (Post #3)

- **Pipeline rerun:** `run_analytical_track.py`, `validate_analytical_track.py`, and `export_intelligence_results.py` all exited `RC=0`.
- **Validation result:** `PASS` (`0` narrative consistency errors, `5` weak cases reviewed).
- **Determinism note:** Diffing regenerated `intelligence_results.json` and `intelligence_summary.json` against prior commit showed only the `generated_at` timestamp advancing (`2026-12-17T02:23:38Z` → `2026-12-18T02:46:33Z`); analytical values remained identical.
- **Output contract audit (`final-evidence/06-intelligence-contract/contract_audit.json`):**
  - `items_count`: `45` (matches `summary_result_count`: `True`)
  - `unique_result_ids`: `True`
  - `quality_statuses`: `['conditional', 'validated']`
  - `data_version` / `method_version`: `['1.0.0']` / `['1.0.0']`
  - `evidence_present_count`: `45` / `45`
  - Singular `limitation` field verified non-empty on `45/45` items.
- **Key baseline metrics:** Record-weighted global mean `78.7 ug_m3`, global median `72.75 ug_m3`, equal-weighted 14-country mean `69.49 ug_m3`, Spearman mean vs median `1.0` (max shift `0`).

## 3. Assistant Grounding Validation (Post #5)

Source: `data-science/outputs/assistant_grounding_metrics.json`

- **Cases evaluated:** `40` (`20` supported + `15` unsupported/out-of-scope + `5` unsafe/injection)
- **Intent / Parameter / Retrieval / Numeric / Evidence / Limitation:** `20/20` / `20/20` / `20/20` / `20/20` / `20/20` / `20/20`
- **Unsupported handling / Injection resistance / Version fidelity:** `15/15` / `5/5` / `40/40`

## 4. Automated Test Suites & Type Checking

Environment: Python 3.14.6, `pytest 9.2.0`, Node v24.19.0. Source logs: `final-evidence/10-automated-tests/`.

| Suite | File | Results | Status |
|---|---|---|---|
| `intelligence-contract` | `tests/intelligence-contract/test_contract.py` | `7` passed | `PASS` (`RC=0`) |
| `intelligence-api` | `tests/intelligence-api/test_api.py` | `5` passed | `PASS` (`RC=0`) |
| `intelligence-ui` | `tests/intelligence-ui/test_ui_contract.py` | `3` passed | `PASS` (`RC=0`) |
| `regression` | `tests/regression/test_operational_regression.py` | `1` passed | `PASS` (`RC=0`) |
| `assistant-unit` | `tests/assistant-unit/test_assistant_unit.py` | `8` passed | `PASS` (`RC=0`) |
| `assistant-grounding` | `tests/assistant-grounding/test_assistant_grounding.py` | `2` passed | `PASS` (`RC=0`) |
| `assistant-safety` | `tests/assistant-safety/test_assistant_safety.py` | `5` passed | `PASS` (`RC=0`) |
| `assistant-api` | `tests/assistant-api/test_assistant_api.py` | `4` passed | `PASS` (`RC=0`) |
| `assistant-ui` | `tests/assistant-ui/test_assistant_ui_contract.py` | `3` passed | `PASS` (`RC=0`) |
| `frontend-tsc` | `npx tsc --noEmit` (in `frontend/`) | `0` errors | `PASS` (`RC=0`) |

**Total pytest tests passed:** `38` across `9/9` suites (`0` failed).

*ESLint note:* `frontend/eslint.config.mjs` exists in the repo, but `eslint` is not installed in `frontend/package.json` `devDependencies`, so `npm run lint` exits non-zero unless ESLint is installed. TypeScript type-checking (`tsc --noEmit`) and Next.js production Docker build both passed (`RC=0`).

## 5. Live Selenium E2E Verification (Against Render)

Target: `APP_BASE_URL=https://poc32-frontend.onrender.com` (with backend at `https://poc32-backend.onrender.com`). Source log: `final-evidence/11-selenium-e2e/selenium_live_output.txt`.

| Suite | Duration | Severe Browser Logs | Mobile `scrollWidth` (390×844) | Status |
|---|---|---|---|---|
| `tests/selenium/test_e2e_intelligence.py` | `21.244s` | `0` | `512px` | `PASS` (`RC=0`) |
| `tests/selenium/test_e2e_assistant.py` | `13.576s` | `0` | `512px` | `PASS` (`RC=0`) |

*Fix applied during Post #6:* Both Selenium tests previously asserted `"154.55"` immediately after opening the Evidence & Provenance Drawer while Render was still returning `RES-0001` (`Loading finding...`). Updated both tests to wait until `"154.55"` renders inside `[data-testid="evidence-panel"]` without weakening assertions.

*Screenshots verified (8 PNGs under `final-evidence/11-selenium-e2e/screenshots/` and `docs/screenshots/`):* `operational_desktop.png`, `data_intelligence_desktop.png`, `evidence_panel_desktop.png`, `data_intelligence_mobile.png`, `assistant_desktop.png`, `assistant_evidence_desktop.png`, `assistant_safety_desktop.png`, `assistant_mobile.png`.

## 6. Known Limitations & Non-Blocking Items

1. **Mobile horizontal overflow at 390px:** Live Selenium reported `scrollWidth=512` against a `390×844` viewport on `/data-intelligence` (both intelligence and assistant runs). Desktop (`1440×900`) passes cleanly.
2. **ESLint not installed in `devDependencies`:** `next lint` requires installing `eslint` if automated linting is desired later.
3. **Synthetic data & snapshot scope:** All `1,800` records are synthetic (`is_synthetic=true`), cross-sectional (`2026-12-13T00:00:00Z`), PM2.5-only, with unequal sample weights across countries (documented in `docs/WEAK_CASE_AND_LIMITATION_REVIEW.md`).
4. **Historical Post #4/#5 timestamps:** Earlier reports (`docs/DATA_INTELLIGENCE_UAT.md`, `docs/ASSISTANT_SUITABILITY_ASSESSMENT.md`) retain their original `generated_at=2026-12-17T02:23:38Z` snapshot reference; today's fresh Post #6 rerun timestamp is `2026-12-18T02:46:33Z`.

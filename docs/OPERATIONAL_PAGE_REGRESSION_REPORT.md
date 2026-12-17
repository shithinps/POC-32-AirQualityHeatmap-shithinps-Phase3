# Operational Page Regression Report
- **Existing Route:** `/` (`frontend/app/page.tsx`) — preserved unchanged
- **Existing Primary Visual:** MapLibre GL heatmap (`frontend/components/MapStage.tsx`) — unchanged
- **Existing Filter / Interaction:** Country filter (`India` tested), CSV export, station dossier, Info modal — preserved unchanged
- **Existing API Endpoints:** `/api/health`, `/api/stats`, `/api/stations?country=India`, `/api/geojson` — all `200 OK`
- **Navigation:** `Topbar.tsx` updated with `Operational View` (`/`) and `Data Intelligence` (`/data-intelligence`)
- **Mobile Behaviour:** Existing route untouched; `/data-intelligence` uses responsive grids & scrollable tables
- **Tests:** `test_operational_regression.py` PASS, `test_e2e_intelligence.py` PASS (`11.743s`), `npm run build` PASS
- **Issues Found & Fixed:** Selenium `.text` returned CSS-uppercased `LIMITATION` — updated test assertion to lowercase. Aligned contract validator types (`entity_id` integer, `evidence[].contribution` string) to real Post #3 JSON without altering Post #3 outputs.
- **Final Regression Result:** **PASS**

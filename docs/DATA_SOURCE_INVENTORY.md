# Data Source Inventory

## Project
- **PoC ID:** PoC 32
- **PoC Title:** Air Quality Heatmap
- **Phase 2 Repository:** https://github.com/shithinps/POC-32-AirQualityHeatmap-shithinps-Phase2
- **Phase 3 Repository:** https://github.com/shithinps/POC-32-AirQualityHeatmap-shithinps-Phase3

## Existing Application Data Flow
| Source | Type | Access Method | Current Usage | Raw Size | Record Count | Sensitivity | Phase 3 Decision |
|---|---|---|---|---:|---:|---|---|
| `data/air_quality_stations.json` (generated via `fetch_air_quality.py`) | Synthetic | Local JSON loaded by FastAPI backend (`main.py`) at `/api/stations` and `/api/stats` | Feeds MapLibre heatmap layer, country/city filters, station inspector, and CSV export | 0.1938 MB (203206 bytes) | 1800 | Synthetic (No PII) | Use after canonical standardization |
| Unused template scripts (`download_ev_dataset.py`, `fetch_data.py`) | Synthetic | Root utility scripts | Not called by `main.py` or frontend runtime | N/A | 0 | Synthetic | Exclude |

## Excluded Sources
- `download_ev_dataset.py` and `fetch_data.py` are excluded because they are unrelated domain template utilities unused by the Air Quality Heatmap application.

## Licensing or Access Notes
- Station records are generated deterministically by `fetch_air_quality.py` inside the repository with no external API key requirements or rate limits.

## Data Risks
- Simulated PM2.5, PM10, and population exposure values are explicitly tagged with `is_synthetic = true` so downstream analytics distinguish them from live regulatory sensor feeds.

## Selected Phase 3 Source
- `data/air_quality_stations.json` extracted to `data/source-sample/source_sample.csv` and standardized into `data/canonical/intelligence_data.csv`.

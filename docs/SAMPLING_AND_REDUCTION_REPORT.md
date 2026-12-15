# Sampling and Reduction Report

## Original Source
- `data/air_quality_stations.json` (generated deterministically by `fetch_air_quality.py`)

## Original Size & Counts
- **Size:** 0.1938 MB (203206 bytes)
- **Record Count:** 1800 records across 14 countries
- **Column Count:** 13 columns (`id, name, city, country, country_code, lat, lng, pm25, pm10, intensity, aqi_category, status_color, population_exposed`)

## Retention & Fallback Sampling Strategy
- **Primary Strategy (Applied):** **Full-population retention** (`is_sampled: false`). Because the complete dataset contains 1800 rows (0.1938 MB), which is well below the 10,000-row and 5 MB program limits, 100% of records are retained without downsampling.
- **Fallback Sampling Method:** Stratified sampling (`stratified_by_country_and_aqi_category`, `random_seed = 42`) is implemented in `scripts/data_pipeline/sample_data.py` as a fallback only if future source extracts exceed `MAX_ROWS = 10,000`.

## Timestamp & Snapshot Semantics
- The source dataset represents a cross-sectional synthetic spatial snapshot rather than live streaming sensor telemetry. `observed_at` (`2026-12-13T00:00:00Z`) records the standardized synthetic dataset snapshot generation timestamp, not real-world physical sensor measurement times.

## Field Reduction & Privacy Checks
- **Removed Fields:** `status_color` (UI styling hex code) and `intensity` (duplicate alias of `pm25`).
- **Removed Records:** 0 records removed.
- **Sensitive Data:** Verified zero PII, credentials, or restricted identifiers exist.

## Final Source Sample Artifact
- **Path:** `data/source-sample/source_sample.csv` (1800 rows, 13 columns, 0.1938 MB)

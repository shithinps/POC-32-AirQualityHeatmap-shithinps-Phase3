# Phase 3 Canonical Data Foundation — PoC 32 (Air Quality Heatmap)

This directory contains the governed Phase 3 data contract (`v1.0.0`) for **PoC 32: Air Quality Heatmap**.

## Directory Structure
- `manifest.json` — Dataset identity, provenance, record counts, and file size metadata.
- `schema.json` — Field-level types, nullability, uniqueness, and allowed enum values.
- `source-sample/source_sample.csv` — Stratified local representative sample extracted from `data/air_quality_stations.json`.
- `canonical/intelligence_data.csv` — Single source of truth adhering to the mandatory 20-column canonical schema (`UTF-8`, `snake_case`, ISO-8601).
- `published/intelligence_data.json` — Deployment-ready JSON artifact generated directly from `canonical/intelligence_data.csv`.
- `quality/` — Automated validation report (`validation_report.json`), statistical profile (`data_profile.json`), and sampling notes (`sampling_report.md`).

## Reproducibility
```bash
python scripts/data_pipeline/extract_data.py
python scripts/data_pipeline/sample_data.py
python scripts/data_pipeline/standardize_data.py
python scripts/data_pipeline/publish_data.py
python scripts/data_pipeline/validate_data.py
```

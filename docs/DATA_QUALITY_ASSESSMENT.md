# Data Quality Assessment

## Validation Command and Result
- **Command:** `python scripts/data_pipeline/validate_data.py`
- **Result:** `PASS` (0 blocking issues)

## Completeness
- 19 of 20 canonical columns have 0 nulls (100.0%). `related_entity_id` is intentionally `null` across all 1800 rows.

## Uniqueness
- 1800 unique `record_id`, `entity_id`, `source_record_id`, and `(latitude, longitude)` pairs (0 duplicates).

## Validity
- All values satisfy `data/schema.json` constraints (`metric_value` in `[5.0, 236.8]`, valid WGS84 coordinates, valid ISO-8601 UTC dates, valid 5-tier EPA AQI enums).

## Consistency
- `pm25` uses `ug/m3` across 100% of rows (`mixed_units = {}`). Record-level value equality verified between `published/intelligence_data.json` and `canonical/intelligence_data.csv`.

## Accuracy Against Source Sample
- Verified 1:1 parity against `/data/source-sample/source_sample.csv` across all 1800 records.

## Provenance
- 100% traced to `fetch_air_quality_generator`, `is_synthetic = True`, `data_version = 1.0.0`.

## Safety
- Zero PII, credentials, or restricted data present.

## Reproducibility
- Regenerated end-to-end via `/scripts/data_pipeline/` without manual spreadsheet edits.

## Blocking Issues
- None (0 blocking issues found).

## Corrections Applied Through Pipeline
- Added record-level value comparison between `published/intelligence_data.json` and `canonical/intelligence_data.csv` in `scripts/data_pipeline/validate_data.py`.

## Updated Data Version
- `1.0.0` (unchanged; canonical CSV values required no modification).

## Final Quality Result
PASS

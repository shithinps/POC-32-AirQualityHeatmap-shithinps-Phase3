# Data Quality Assessment

## Validation Command and Result
- **Command:** `python scripts/data_pipeline/validate_data.py` & `python data-science/scripts/assess_data_quality.py`
- **Result:** `PASS` (0 blocking issues)

## Quality Dimensions
| Quality Dimension | Assessment |
|---|---|
| Completeness | PASS — 100% populated across 19/20 columns (1800 rows); only optional related_entity_id is null by design. |
| Uniqueness | PASS — 1800 unique record_id, entity_id, and source_record_id values (0 duplicates). |
| Validity | PASS — All types, ISO-8601 dates, WGS84 coordinates, and EPA AQI status enums comply with schema.json (pm25 range 5.0–236.8 ug/m3). |
| Consistency | PASS — Single unit (ug/m3), uniform UTC timestamp format, standardized categories/statuses, and 1:1 published JSON value parity. |
| Accuracy | PASS — Exact 1:1 row and value parity verified against /data/source-sample/source_sample.csv. |
| Representativeness | PASS — Full-population retention (100% of 1800 source records preserved across 14 countries). |
| Timeliness | DOCUMENTED — Single cross-sectional synthetic snapshot (2026-12-13T00:00:00+00:00); non-longitudinal. |
| Provenance | PASS — 100% linked to fetch_air_quality_generator, source_record_id, is_synthetic=True, data_version=1.0.0. |
| Safety | PASS — Zero PII, credentials, or restricted fields present. |
| Reproducibility | PASS — Fully reproducible via /scripts/data_pipeline/ without manual spreadsheet edits. |

## Completeness
- 19 of 20 canonical columns have 0 nulls (100.0%). `related_entity_id` is intentionally `null` across all 1800 rows.

## Uniqueness
- 1800 unique `record_id`, `entity_id`, `source_record_id`, and `(latitude, longitude)` pairs (`0` duplicates).

## Validity
- All values satisfy `data/schema.json` constraints (`metric_value` in `[5.0, 236.8]`, valid WGS84 coordinates, valid ISO-8601 UTC dates, valid 6-tier EPA AQI enums).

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
- None (`0` blocking issues found).

## Corrections Applied Through Pipeline
- Added record-level value comparison between `published/intelligence_data.json` and `canonical/intelligence_data.csv` in `scripts/data_pipeline/validate_data.py` (Post #1 non-blocking enhancement).

## Updated Data Version
- `1.0.0` (unchanged; canonical CSV values required no modification).

## Final Quality Result
PASS

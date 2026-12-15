# Canonical Data Profile

## Project
- **PoC ID:** PoC 32
- **PoC Title:** Air Quality Heatmap
- **Canonical Source:** `/data/canonical/intelligence_data.csv`

## Canonical Data Version
- `1.0.0`

## File Size
- `0.502 MB` (526346 bytes)

## Dataset Dimensions
- **Record Count:** 1800
- **Column Count:** 20
- **Unique Entities (`entity_id`):** 1800
- **Unique Related Entities (`related_entity_id`):** 0 (intentionally nullable)

## Record-Type Distribution
- `air_quality_station`: 1800 (100.0%)

## Source Distribution
- `fetch_air_quality_generator`: 1800 (100.0%)

## Synthetic / Non-Synthetic Distribution
- **Synthetic (`is_synthetic == True`):** 1800 records (100.0%)
- **Non-Synthetic (`is_synthetic == False`):** 0 records (0.0%)

## Field Completeness
| Column | Dtype | Expected Role | Non-Null | Null | Null % | Unique |
|---|---|---|---:|---:|---:|---:|
| `record_id` | str | Primary unique record identifier | 1800 | 0 | 0.0% | 1800 |
| `record_type` | str | Entity/record classification | 1800 | 0 | 0.0% | 1 |
| `observed_at` | str | Synthetic snapshot generation timestamp (ISO-8601 UTC) | 1800 | 0 | 0.0% | 1 |
| `entity_id` | int64 | Monitoring station entity identifier | 1800 | 0 | 0.0% | 1800 |
| `related_entity_id` | float64 | Optional parent network identifier (nullable) | 0 | 1800 | 100.0% | 0 |
| `entity_name` | str | Human-readable station name | 1800 | 0 | 0.0% | 1217 |
| `category` | str | Country grouping dimension | 1800 | 0 | 0.0% | 14 |
| `subcategory` | str | City grouping dimension | 1800 | 0 | 0.0% | 20 |
| `status` | str | EPA AQI severity category | 1800 | 0 | 0.0% | 5 |
| `stage` | str | Operational monitoring lifecycle stage | 1800 | 0 | 0.0% | 1 |
| `metric_name` | str | Primary air-quality metric key (pm25) | 1800 | 0 | 0.0% | 1 |
| `metric_value` | float64 | PM2.5 concentration numeric value | 1800 | 0 | 0.0% | 1071 |
| `metric_unit` | str | Standardized concentration unit (ug/m3) | 1800 | 0 | 0.0% | 1 |
| `text_value` | str | Descriptive station advisory summary | 1800 | 0 | 0.0% | 1800 |
| `latitude` | float64 | WGS84 station latitude | 1800 | 0 | 0.0% | 1800 |
| `longitude` | float64 | WGS84 station longitude | 1800 | 0 | 0.0% | 1799 |
| `source_name` | str | Generator/source provenance identifier | 1800 | 0 | 0.0% | 1 |
| `source_record_id` | int64 | Original source station key | 1800 | 0 | 0.0% | 1800 |
| `is_synthetic` | bool | Synthetic data provenance flag | 1800 | 0 | 0.0% | 1 |
| `data_version` | str | Canonical dataset schema/package version | 1800 | 0 | 0.0% | 1 |

## Numerical Coverage
- **Metric Name:** `pm25` (1800 non-null, 0 invalid/infinite)
- **Metric Unit:** `ug/m3` (100% consistent)
- **Min:** 5.0 ug/m3 | **Median:** 72.75 ug/m3 | **Mean:** 78.7 ug/m3 | **Max:** 236.8 ug/m3 | **Std:** 46.43 ug/m3

## Date and Time Coverage
- **Parseable Rate:** 100.0% (1800/1800)
- **Earliest / Latest:** `2026-12-13T00:00:00+00:00` (1 unique date / 1 unique month — synthetic snapshot timestamp)

## Category and Status Coverage
### Country Distribution (`category` — 14 Countries)
| Country | Record Count | Share |
|---|---:|---:|
| india | 445 | 24.72% |
| china | 183 | 10.17% |
| united_states | 176 | 9.78% |
| france | 100 | 5.56% |
| united_arab_emirates | 99 | 5.5% |
| germany | 98 | 5.44% |
| mexico | 95 | 5.28% |
| japan | 94 | 5.22% |
| united_kingdom | 89 | 4.94% |
| south_korea | 89 | 4.94% |
| egypt | 87 | 4.83% |
| brazil | 86 | 4.78% |
| singapore | 80 | 4.44% |
| australia | 79 | 4.39% |

### EPA AQI Severity Distribution (`status` — 6 Tiers)
| Status | Record Count | Share |
|---|---:|---:|
| `unhealthy` | 1015 | 56.39% |
| `unhealthy_for_sensitive_groups` | 303 | 16.83% |
| `moderate` | 241 | 13.39% |
| `very_unhealthy` | 155 | 8.61% |
| `good` | 86 | 4.78% |

### Lifecycle Stage Distribution (`stage`)
- `active_monitoring`: 1,800 records (100.0%)

## Geographic Coverage
- **Valid Coordinates:** 1800 / 1800 (0 invalid, 1800 unique pairs)
- **Latitude Range:** -34.9019 to 53.1906
- **Longitude Range:** -119.4599 to 152.1448

## Text Coverage
- **Non-Null `text_value` Count:** 1800 (0 empty, 0 truncated, avg length 88.91 chars, max length 115 chars)

## Important Observations
1. Cross-sectional synthetic spatial snapshot (`2026-12-13T00:00:00Z`) covering 1,800 unique stations across 14 countries and 63 cities.
2. All 6 EPA AQI severity tiers (`good` through `hazardous`) are populated with 0 missing required fields.
3. Single pollutant (`pm25` in `ug/m3`) and single lifecycle stage (`active_monitoring`) exist.

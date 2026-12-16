# Analytical Method Report

## Project
- **PoC 32 — Air Quality Heatmap** (Phase 3 Post #3)

## Canonical Data Version
- `1.0.0` (`/data/canonical/intelligence_data.csv`)

## Method Version
- `1.0.0` (`data-science/scripts/track-specific/comparative_intelligence.py`)

## Target User
- Environmental Data Analysts benchmarking synthetic cross-regional PM2.5 distributions.

## Analytical Question
- How do observed synthetic PM2.5 concentrations and EPA AQI category distributions compare across the 14 countries, 20 cities, and 1,800 monitoring stations in the canonical snapshot?

## Decision to Be Supported
- Structured cross-country, cross-city, and station-level comparative benchmarking of synthetic PM2.5 distributions and AQI severity tiers for analytical review.

## Approved Track
- **Track A — Comparative Intelligence**

## Input Contract & Excluded Fields
- 13 required fields (`0` nulls, unit `ug_m3`); excluded `related_entity_id`, `text_value`, `record_type`, `source_name`, `source_record_id`, `stage`, `title`.

## Missing-Value Handling
- Fail-fast schema and null check (`0` missing values).

## Baseline
- Record-weighted global mean = `78.7 ug_m3`, global median = `72.75 ug_m3`, equal-weighted 14-country mean = `69.49 ug_m3`. Top simple country mean: `egypt` (`154.55 ug_m3`); lowest: `australia` (`26.65 ug_m3`).

## Selected Method & Parameters
- Deterministic multi-level comparative aggregation (`MIN_GROUP_SIZE = 5`, `TRIM_PCT = 0.10`, tie-breaking `mean_pm25 DESC, median_pm25 DESC, group_key ASC`).

## Data Leakage Assessment
- `status` is deterministically derived from `pm25` thresholds and is reported strictly as a descriptive breakdown, never as a predictor of `pm25`. Identifiers are excluded from features. Single snapshot (`2026-12-13T00:00:00Z`) prevents temporal leakage.

## Method Execution & Intelligence Results

### Country-Level Comparative Rankings (14 Countries, `ug_m3`)
| Mean Rank | Median Rank | Country | Stations (`n`) | Mean PM2.5 | Median PM2.5 | 10% Trimmed Mean | Std Dev | Gap vs Global Mean | `very_unhealthy` Share |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | egypt | 87 | 154.55 | 156.6 | 154.95 | 19.22 | +75.85 | 60.92% |
| 2 | 2 | china | 183 | 121.49 | 121.6 | 120.98 | 25.33 | +42.79 | 13.11% |
| 3 | 3 | india | 445 | 104.84 | 94.8 | 100.35 | 46.88 | +26.14 | 17.53% |
| 4 | 4 | united_arab_emirates | 99 | 95.42 | 94.5 | 95.16 | 18.29 | +16.72 | 0.0% |
| 5 | 5 | mexico | 95 | 87.63 | 87.2 | 88.13 | 18.08 | +8.93 | 0.0% |
| 6 | 6 | south_korea | 89 | 78.44 | 75.6 | 78.43 | 20.75 | -0.26 | 0.0% |
| 7 | 7 | brazil | 86 | 67.44 | 65.8 | 67.6 | 18.91 | -11.26 | 0.0% |
| 8 | 8 | united_states | 176 | 58.22 | 57.45 | 57.96 | 24.06 | -20.48 | 0.0% |
| 9 | 9 | france | 100 | 41.78 | 41.2 | 41.03 | 18.29 | -36.92 | 0.0% |
| 10 | 10 | united_kingdom | 89 | 36.58 | 35.4 | 35.59 | 20.96 | -42.12 | 0.0% |
| 11 | 11 | singapore | 80 | 36.54 | 34.9 | 36.15 | 17.68 | -42.16 | 0.0% |
| 12 | 12 | japan | 94 | 33.35 | 33.9 | 32.71 | 19.58 | -45.35 | 0.0% |
| 13 | 13 | germany | 98 | 29.92 | 28.7 | 28.98 | 17.79 | -48.78 | 0.0% |
| 14 | 14 | australia | 79 | 26.65 | 23.7 | 25.56 | 16.58 | -52.05 | 0.0% |

### City-Level Comparative Rankings (20 Cities, `ug_m3`)
| City Rank | City | Country | Stations (`n`) | Mean PM2.5 | Median PM2.5 | Gap vs Global Mean | Gap vs Country Mean |
|---|---|---|---|---|---|---|---|
| 1 | new_delhi | india | 84 | 185.65 | 187.75 | +106.94 | +80.80 |
| 2 | cairo | egypt | 87 | 154.55 | 156.6 | +75.85 | +0.00 |
| 3 | beijing | china | 80 | 140.64 | 139.3 | +61.94 | +19.15 |
| 4 | mumbai | india | 92 | 116.28 | 115.4 | +37.58 | +11.44 |
| 5 | shanghai | china | 103 | 106.62 | 105.6 | +27.91 | -14.87 |
| 6 | dubai | united_arab_emirates | 99 | 95.42 | 94.5 | +16.72 | +0.00 |
| 7 | mexico_city | mexico | 95 | 87.63 | 87.2 | +8.93 | +0.00 |
| 8 | chennai | india | 86 | 86.82 | 86.45 | +8.12 | -18.02 |
| 9 | seoul | south_korea | 89 | 78.44 | 75.6 | -0.26 | +0.00 |
| 10 | bengaluru | india | 93 | 72.73 | 71.1 | -5.98 | -32.12 |
| 11 | los_angeles | united_states | 97 | 68.36 | 69.5 | -10.35 | +10.14 |
| 12 | kochi | india | 90 | 68.14 | 65.05 | -10.56 | -36.70 |
| 13 | são_paulo | brazil | 86 | 67.44 | 65.8 | -11.26 | +0.00 |
| 14 | new_york | united_states | 79 | 45.77 | 48.4 | -32.93 | -12.45 |
| 15 | paris | france | 100 | 41.78 | 41.2 | -36.92 | +0.00 |
| 16 | london | united_kingdom | 89 | 36.58 | 35.4 | -42.12 | +0.00 |
| 17 | singapore | singapore | 80 | 36.54 | 34.9 | -42.16 | +0.00 |
| 18 | tokyo | japan | 94 | 33.35 | 33.9 | -45.35 | +0.00 |
| 19 | berlin | germany | 98 | 29.92 | 28.7 | -48.78 | +0.00 |
| 20 | sydney | australia | 79 | 26.65 | 23.7 | -52.05 | +0.00 |

### EPA AQI Severity Tier Distribution (1,800 Stations)
| EPA AQI Status Tier | Stations (`n`) | Share (%) | Mean PM2.5 (`ug_m3`) | Min PM2.5 | Max PM2.5 |
|---|---|---|---|---|---|
| good | 86 | 4.78% | 6.6 | 5.0 | 11.7 |
| moderate | 241 | 13.39% | 25.08 | 12.2 | 35.4 |
| unhealthy_for_sensitive_groups | 303 | 16.83% | 45.41 | 35.5 | 55.3 |
| unhealthy | 1015 | 56.39% | 92.41 | 55.5 | 150.2 |
| very_unhealthy | 155 | 8.61% | 177.38 | 150.6 | 236.8 |
| hazardous | 0 | 0.0% | N/A | N/A | N/A |

## Explainability, Assumptions, Limitations & Unsupported Uses
- **Explainability:** Exact arithmetic aggregations with sample counts (`n`), unit (`ug_m3`), and baseline gaps.
- **Assumptions:** Equal per-station weight within group means; `min_group_size = 5`.
- **Limitations:** Synthetic snapshot (`is_synthetic = True`, `2026-12-13T00:00:00Z`), single pollutant (`pm25`), unequal country sample sizes (`india` n=445 vs n=79–100), absent `hazardous` tier.
- **Unsupported Uses:** Real-world air-quality telemetry, public-health advisories, regulatory enforcement, trend forecasting, or physical mitigation allocation.

# Representativeness Assessment

## Project and Case-Study Purpose
- **Project:** PoC 32 — Air Quality Heatmap
- **Case-Study Purpose:** Enable comparative benchmarking of synthetic PM2.5 distributions, EPA AQI severity tiers, and regional station patterns across international monitoring locations.

## Canonical Data Version
- `1.0.0`

## Original Sampling Method
- **Full-population retention (`is_sampled: false`)**, with stratified sampling (`stratified_by_country_and_aqi_category`, `random_seed = 42`) reserved strictly as a fallback when rows exceed `MAX_ROWS = 10,000`.

## Source Sample Summary
- `/data/source-sample/source_sample.csv`: 1800 records, 13 columns, `0.1938 MB`, 14 countries, 20 cities.

## Canonical Record Summary
- `/data/canonical/intelligence_data.csv`: 1800 records, 20 columns, `0.502 MB`, **100.0% retention** of source records.

## Coverage Assessment
### Categories
- All **14 countries** (`category`, ranging from australia: 79 to india: 445) and **20 cities** (`subcategory`) are preserved in exact 1:1 proportions.

### Time Periods
- Single cross-sectional synthetic snapshot (`2026-12-13T00:00:00+00:00`). Supports snapshot comparative benchmarking; excludes longitudinal forecasting.

### Geography
- Global multi-continent coverage (`latitude` `-34.9019` to `53.1906`, `longitude` `-119.4599` to `152.1448`) across 1800 unique coordinates.

### Status and Process Stages
- All **5 EPA AQI tiers** preserved: `unhealthy` (1015), `unhealthy_for_sensitive_groups` (303), `moderate` (241), `very_unhealthy` (155), `good` (86); `stage`: `active_monitoring` (1800).

### Severity and Rare Records
- High-severity tail stations (`very_unhealthy` = 155, `hazardous` = 0, total = **155 stations**) are 100% retained.

### Scenario Boundaries
- Spans clean baseline (`5.0 ug/m3`) through extreme synthetic pollution (`236.8 ug/m3`).

### Text Groups
- All 1800 records include descriptive station summaries (`text_value`, avg 88.91 chars, max 115 chars).

### Network Relationships
- Independent station entities (`related_entity_id` is `null`) grouped geographically by `category` (country) and `subcategory` (city).

## Underrepresented Areas
1. Longitudinal time history (1 synthetic snapshot timestamp).
2. Secondary pollutants (`PM10`, `NO2`, `O3`, `SO2`, `CO`) and weather covariates.
3. Rural/background monitors relative to 20 urban centers.

## Missing Case-Study Behaviour
- Temporal pollution trajectories over days/seasons and multi-pollutant chemical interactions.

## Sampling Bias
- Zero downsampling bias (100% population retained). Source values reflect calibrated synthetic regional profiles (`is_synthetic = True`) rather than live physical regulatory sensor feeds.

## Impact on Future Analysis
- Cross-regional Comparative Intelligence (Track A) is strongly supported for synthetic benchmarking; Trend and Predictive tracks are excluded, and synthetic outputs must not be presented as real-world health advisories.

## Required Correction
- None required; documented and enforced via Post #2 analytical track gating.

## Representativeness Result
PASS

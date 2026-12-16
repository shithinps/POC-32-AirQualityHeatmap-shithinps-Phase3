# Analytical Track Execution Plan

## Project
- **PoC ID:** PoC 32 | **PoC Title:** Air Quality Heatmap | **Stage:** Phase 3 Post #3

## Canonical Data Version
- `1.0.0` (`/data/canonical/intelligence_data.csv`, 1,800 records, 20 columns)

## Confirmed Data Archetype
- **Entity / Snapshot** (`record_type = measurement`, snapshot `2026-12-13T00:00:00Z`)

## Target User
- Environmental Data Analysts evaluating cross-country, cross-city, and station-level synthetic PM2.5 distributions and EPA AQI severity tiers.

## Primary Analytical Question
- How do observed synthetic PM2.5 concentrations and EPA AQI category distributions compare across the 14 countries, 20 cities, and 1,800 monitoring stations in the canonical snapshot?

## Decision to Be Supported
- Structured cross-country, cross-city, and station-level comparative benchmarking of synthetic PM2.5 distributions and AQI severity tiers for analytical review (strictly framed as synthetic snapshot comparisons, not real-world health advisories or mitigation allocation).

## Approved Primary Track
- **Track A — Comparative Intelligence** (`method_version = 1.0.0`)

## Approved Supporting Track
- **None** (Track C, D, E remain conditional options only; Track B, F, G, H are rejected).

## Input Fields
- `record_id`, `entity_id`, `category`, `subcategory`, `status`, `metric_name`, `metric_value`, `metric_unit`, `latitude`, `longitude`, `observed_at`, `is_synthetic`, `data_version`

## Excluded Fields
- `related_entity_id` (100% null), `text_value` (deterministic template), `record_type`, `source_name`, `source_record_id`, `stage`, `title`

## Missing-Value Handling
- Fail-fast schema and null validation (`0` nulls across all 13 required input columns).

## Baseline
- Record-weighted global mean PM2.5 (`78.7 ug_m3`), global median (`72.75 ug_m3`), equal-weighted 14-country mean (`69.49 ug_m3`), and unweighted country simple averages (`min_group_size = 5`).

## Selected Method
- Deterministic Track A comparative aggregation across 14 countries, 20 cities, 6 EPA AQI tiers (5 populated, 1 absent), and extreme stations with `min_group_size = 5`, 10%-trimmed mean robustness, and deterministic tie-breaking (`mean_pm25 DESC, median_pm25 DESC, group_key ASC`).

## Validation Approach
- Independent recalculation (`0` mismatches), minimum group size (`n >= 5`), tie-handling check, Spearman rank stability (`rho = 1.0`), and unequal-sample sensitivity (`india` 7-city sample vs single-city countries).

## Expected Intelligence Results
- `data-science/outputs/intelligence_results.json` (45 validated records), `intelligence_summary.json`, `validation_metrics.json`, and `weak_case_review.json`.

## Stop Conditions
- Halt if `data_version != 1.0.0`, nulls/unit mismatches appear, group size `< 5`, or independent recalculation differs.

## Known Limitations
- Cross-sectional synthetic snapshot (`2026-12-13T00:00:00Z`, `is_synthetic = True`), single pollutant (`pm25`), unequal country station counts.

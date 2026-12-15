# Analytical Readiness Report

## Target User
- **Environmental Data Analysts** evaluating cross-country, cross-city, and station-level synthetic PM2.5 distributions.

## Canonical Data Version
- `1.0.0`

## Confirmed Data Archetype
- **Entity / Snapshot** (1800 synthetic monitoring stations in snapshot `2026-12-13T00:00:00+00:00`).

## Primary Analytical Question
- *How do observed synthetic PM2.5 concentrations and EPA AQI category distributions compare across the 14 countries, 20 cities, and 1800 monitoring stations in the canonical snapshot?*

## Decision to Be Supported
- Provide structured cross-country, cross-city, and station-level comparative benchmarking of synthetic PM2.5 distributions and AQI severity tiers for analytical review (explicitly framed as synthetic snapshot comparisons rather than real-world public-health advisories or physical mitigation allocation).

## Data Coverage Summary
- 1800 records, 20 columns, `0.502 MB`, 14 countries, 20 cities, 1800 unique coordinates, all 5 EPA AQI tiers (`unhealthy`: 1015, `unhealthy_for_sensitive_groups`: 303, `moderate`: 241, `very_unhealthy`: 155, `good`: 86; `pm25` in `ug/m3`: min `5.0`, median `72.75`, mean `78.7`, max `236.8`, std `46.43`).

## Quality Summary
- `PASS` (0 blocking issues; full schema, manifest, and published JSON value-level parity).

## Representativeness Summary
- `PASS` (100% full-population retention preserving all 155 `very_unhealthy` and `hazardous` tail stations).

## Track Readiness Matrix
| Track | Status | Evidence | Missing Requirement | Recommendation |
|---|---|---|---|---|
| Track A — Comparative Intelligence | **Supported** | 14 countries and 20 cities (79–445 stations/country) with 100% populated synthetic pm25 (ug/m3) and 5 EPA AQI status tiers. | None | Sole approved primary track for Post #3: compare observed synthetic PM2.5 distributions across countries, cities, monitoring stations, and documented AQI categories. |
| Track B — Trend Intelligence | **Not supported** | observed_at has 1 unique value (2026-12-13T00:00:00+00:00); zero repeated temporal measurements. | Repeated longitudinal observations across ordered periods. | Reject strictly. |
| Track C — Risk & Priority Intelligence | **Conditionally supported** | Synthetic severity indicators exist (pm25 range 5.0–236.8 ug/m3; 155 very_unhealthy/hazardous stations), but lack real-world population exposure, emission inventories, or verified telemetry. | Verified real-world sensor telemetry and exposure/vulnerability weights for operational decision-making. | Future conditional option only; not independently approved for Post #3 implementation. |
| Track D — Anomaly Intelligence | **Conditionally supported** | 1800 comparable station records allow statistical peer-group outlier detection (IQR/Z-score vs country/city medians). | Temporal baseline to distinguish transient spikes from chronic regional exposure. | Future conditional option only. |
| Track E — Segmentation Intelligence | **Conditionally supported** | 14 countries, 20 cities, coordinates, and 5 EPA AQI tiers support basic grouping. | Additional environmental/land-use covariates for richer unsupervised clustering. | Future conditional option only. |
| Track F — Predictive Intelligence | **Not supported** | Cross-sectional synthetic snapshot (1 timestamp) lacks historical outcome trajectories and non-leaking predictors. | Historical time-ordered outcomes, exogenous features, and valid future target. | Reject strictly per Section 20 checklist. |
| Track G — Simulation & Scenario Intelligence | **Not supported** | Static snapshot without configurable emission/meteorological inputs or multi-scenario runs. | Parameterised physical dispersion inputs and scenario runs. | Reject strictly. |
| Track H — Text & Theme Intelligence | **Not supported** | text_value is deterministically templated from structured station attributes. | Unstructured human-authored logs or reports. | Reject strictly. |

## Recommended Primary Track
- **Track A — Comparative Intelligence** (Sole approved primary track for Post #3)

## Optional Supporting Track
- **None** (Track C — Risk & Priority Intelligence remains a future conditional option, not independently approved for Post #3)

## Rejected Tracks
- **Track B (Trend), Track F (Predictive), Track G (Simulation), Track H (Text & Theme)**

## Predictive Intelligence Decision
- **REJECTED** — Single cross-sectional snapshot with no historical time-ordered outcomes, no non-leaking predictive features (`status` is deterministically derived from `pm25`), and no future target.

## Important Limitations
1. **Synthetic Data Provenance:** All 1800 records are synthetic (`is_synthetic = True`) and must not be presented as actual public-health conditions or verified grounds for issuing real-world advisories or allocating physical mitigation resources.
2. **Single Snapshot Timestamp:** `observed_at = 2026-12-13T00:00:00+00:00` is a single synthetic snapshot timestamp; longitudinal trends and forecasting are unsupported.
3. **Single Pollutant:** Only `pm25` (`ug/m3`) is included; co-pollutants and meteorological covariates are absent.

## Required Controls for Post #3
- Use `/data/canonical/intelligence_data.csv` (`1.0.0`) / `/data/published/intelligence_data.json` as sole data source.
- Restrict Post #3 implementation strictly to **Track A — Comparative Intelligence** across observed synthetic PM2.5 distributions and AQI categories.
- Preserve the existing Phase 2 operational map page intact.

## Final Result
DATA READY FOR ANALYTICAL TRACK DEVELOPMENT

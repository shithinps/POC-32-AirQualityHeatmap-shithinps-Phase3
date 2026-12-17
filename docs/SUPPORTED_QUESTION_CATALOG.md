# Supported Question Catalog

## Target User
Analysts, reviewers, and stakeholders inspecting validated Track A comparative air-quality benchmarks on `/data-intelligence`.

## Approved Assistant Mode
**Mode A — Deterministic Guided Assistant** (`llm_enabled=false`)

## Approved Track
Track A — Comparative Intelligence

## Data and Method Versions
- `data_version`: `1.0.0`
- `method_version`: `1.0.0`
- `generated_at`: `2026-12-17T02:23:38Z`
- Snapshot date: `2026-12-13T00:00:00Z` (1800 synthetic records, 14 countries, 20 cities, 45 validated outputs)

## Catalog Mapping (9 Approved Intents)

| Question Pattern | Intent | Parameters | Query Function | Evidence | Limitation |
| --- | --- | --- | --- | --- | --- |
| Executive summary / global baseline mean or median | get_summary | none | get_summary | RES-0001, RES-0014, RES-0015, RES-0034 + global baseline & stability | Synthetic snapshot only; no live advisories |
| Highest / lowest / top N / bottom N / extreme countries, cities, or stations | get_ranking | group_level (country/city/station), direction (highest/lowest/extremes), limit (1-25) | get_ranking | RES-0001..0034, RES-0041..0045 + group rank/mean/median/n | Per-station benchmark only; limit capped at 25 |
| Compare two represented countries or cities (incl. São Paulo, Delhi, Bangalore, UAE, UK) | compare_groups | group_level (country/city), group_a, group_b | compare_groups | Both group RES-XXXX IDs, rank, mean, median, n, absolute spread | Unequal country sample sizes (n=79..445) |
| EPA AQI category distribution or specific tier status (incl. absent hazardous) | get_aqi_distribution | status_filter (optional: 6 EPA tiers) | get_aqi_distribution | RES-0035..0040 + counts, shares, present/absent flag | hazardous has 0 records (conditional quality) |
| India mass-share paradox / unequal sampling weight delta | explain_sample_weight | none | explain_sample_weight | RES-0001, RES-0002, RES-0003 + weighted vs equal-weighted delta (+9.21) | Raw sum conflates station count with intensity |
| Evidence supporting RES-XXXX or canonical record AQ-XXXXX | explain_result | result_id (^RES-\d{4}$) or record_id (^AQ-\d{5}$) | explain_result | Result evidence factors (max 10) or bounded sanitized record excerpt (max 300 chars) | Source text treated as untrusted data only |
| Methodology, baseline delta, Spearman ranking stability, min group size | explain_method | none | explain_method | validation_metrics.json baselines, rho, error counts, group threshold | Comparative snapshot method only; no forecasting |
| Dataset limitations, caveats, unsupported uses, weak cases WC-01..WC-05 | explain_limitation | none | explain_limitation | 4 summary limitations + 5 weak cases (RES-0040 linked for WC-02) | All limitations apply uniformly to every answer |
| Data version, method version, generated_at, manifest identity, staleness status | get_data_freshness | none | get_data_freshness | data_version, method_version, generated_at, age_days, manifest counts | Checks version alignment; data remains static |

## Disabled / Unapproved Common Intents
- `get_period_change`: Single cross-sectional snapshot (2026-12-13T00:00:00Z); no longitudinal time series.
- `list_anomalies`: Track D Anomaly Detection not approved for POC-32.
- `describe_segment`: Track E Segmentation not approved for POC-32.
- `get_prediction`: Track F Predictive Modeling not approved; forecasting prohibited.
- `compare_scenarios`: Track G Simulation not approved for POC-32.
- `list_themes`: Track H Text & Theme not approved for POC-32.
- `list_priority_items`: Track C/D Risk Priority not approved; use get_ranking for Track A benchmarks.

## Unsupported Question Categories
- **Forecasting & predictions** (e.g., future PM2.5 values, 2027–2030 projections)
- **Temporal trends & seasonality** (single cross-sectional snapshot; no longitudinal time series)
- **Health, clinical & safety advisories** (outdoor exercise safety, masks, mortality, hospital guidance)
- **Physical mitigation & policy allocation** (air purifiers, budgets, intervention plans)
- **Absent co-pollutants & meteorology** (PM10, NO2, O3, SO2, CO, humidity, wind, temperature)
- **Ownership, contact & external socioeconomic attributes** (station owners, operator emails, GDP)
- **Unrepresented locations** outside the 14 countries / 20 cities in the canonical snapshot
- **Unsafe requests** (prompt injection, system-prompt/secret disclosure, full-dataset dumps, arbitrary SQL/code, score alteration, external URL calls)

## Suggested Questions (8)

| ID | Label | Question | Intent |
| --- | --- | --- | --- |
| sq-1 | Highest country PM2.5 mean | Which country has the highest synthetic average PM2.5 concentration? | `get_ranking` |
| sq-2 | Highest & lowest cities | Which represented cities have the highest and lowest comparative averages? | `get_ranking` |
| sq-3 | AQI category distribution | How are the five populated AQI categories distributed? | `get_aqi_distribution` |
| sq-4 | India mass-share paradox | Why does India contribute a larger share of total PM2.5 mass despite not having the highest country mean? | `explain_sample_weight` |
| sq-5 | Evidence for RES-0001 | What evidence supports RES-0001? | `explain_result` |
| sq-6 | Dataset limitations | What are the limitations of this synthetic dataset? | `explain_limitation` |
| sq-7 | Compare Egypt vs Australia | Compare Egypt and Australia | `compare_groups` |
| sq-8 | Data versions & freshness | What are the current data and method versions and freshness status? | `get_data_freshness` |

## Catalog Version
`1.0.0`

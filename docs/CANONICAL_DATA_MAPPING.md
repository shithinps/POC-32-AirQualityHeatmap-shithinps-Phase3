# Canonical Data Mapping

| Source Field | Canonical Field | Transformation | Required | Example | Notes |
|---|---|---|---|---|---|
| (generated) | `record_id` | Sequential ID `AQ-00001`..`AQ-01800` | Yes | `AQ-00001` | Unique primary key |
| (constant) | `record_type` | Set to `measurement` | Yes | `measurement` | Allowed canonical enum |
| (snapshot) | `observed_at` | ISO-8601 UTC `2026-12-13T00:00:00Z` | No | `2026-12-13T00:00:00Z` | Snapshot timestamp |
| `id` | `entity_id` | Cast to string | No | `STN-0001` | Original station ID |
| (none) | `related_entity_id` | Null / blank | No |  | Single-entity records |
| `name` | `entity_name` | Trimmed to 500 chars | No | `Delhi Central Station` | Station display name |
| `country` | `category` | Lowercase `snake_case` | No | `united_states` | Country grouping |
| `city` | `subcategory` | Lowercase `snake_case` | No | `new_delhi` | City grouping |
| `aqi_category` | `status` | Lowercase `snake_case` | No | `unhealthy` | AQI severity tier |
| (constant) | `stage` | Set to `active_monitoring` | No | `active_monitoring` | Operational state |
| (constant) | `metric_name` | Set to `pm25` | No | `pm25` | Primary pollutant |
| `pm25` | `metric_value` | Float rounded to 2 decimals | No | `142.65` | PM2.5 reading |
| (constant) | `metric_unit` | Set to `ug_m3` | No | `ug_m3` | Micrograms per m3 |
| `city, country, aqi_category, pm10, population_exposed` | `text_value` | Summary string capped at 500 chars | No | `Station in Delhi, India...` | Secondary metrics |
| `lat` | `latitude` | Decimal degrees (6 decimals) | No | `28.613900` | Latitude |
| `lng` | `longitude` | Decimal degrees (6 decimals) | No | `77.209000` | Longitude |
| (constant) | `source_name` | Set to `fetch_air_quality_generator` | Yes | `fetch_air_quality_generator` | Source provenance |
| `id` | `source_record_id` | Cast to string | No | `STN-0001` | Original record ID |
| (constant) | `is_synthetic` | Boolean `true` | Yes | `true` | Synthetic data flag |
| (constant) | `data_version` | Set to `1.0.0` | Yes | `1.0.0` | Matches manifest |

## Standardization Notes
- Removed `status_color` (UI styling) and `intensity` (duplicate of `pm25`).
- UTF-8 encoding, comma-delimited CSV, lowercase `snake_case`, numeric values without unit symbols.

# Analytical Input Contract

| Canonical Field | Analytical Role | Transformation | Required? | Available at Decision Time? | Limitation |
|---|---|---|---|---|---|
| `record_id` | Identifier | String traceability & deterministic tie-break key | Yes | Yes | Excluded from modeling/grouping |
| `entity_id` | Identifier | String station benchmark ID | Yes | Yes | 1:1 with `record_id` in snapshot |
| `category` | Grouping dimension | Exact country grouping key (14 countries) | Yes | Yes | Unequal sample sizes (`india` n=445 vs n=79–100) |
| `subcategory` | Grouping dimension | Exact city grouping key (20 cities) | Yes | Yes | Urban centers only |
| `status` | Grouping dimension (descriptive) | Exact EPA AQI tier grouping (6 tiers) | Yes | Post-measurement derived | Derived from `pm25`; excluded as predictor |
| `metric_name` | Validation key | Verified constant `pm25` | Yes | Yes | Single pollutant |
| `metric_value` | Metric | `float64` aggregated into mean, median, trimmed mean, std, IQR, sum | Yes | Yes | Synthetic values (`5.0`–`236.8 ug_m3`) |
| `metric_unit` | Validation key | Verified constant `ug_m3` | Yes | Yes | Single unit across all 1,800 rows |
| `latitude` | Evidence field | WGS84 station latitude (`-34.9019` to `53.1906`) | Yes | Yes | Synthetic coordinates |
| `longitude` | Evidence field | WGS84 station longitude (`-119.4599` to `152.1448`) | Yes | Yes | Synthetic coordinates |
| `observed_at` | Time index (snapshot) | Constant ISO-8601 UTC (`2026-12-13T00:00:00Z`) | Yes | Yes | Single snapshot timestamp |
| `is_synthetic` | Governance flag | Verified constant `True` | Yes | Yes | Prohibits real-world health claims |
| `data_version` | Governance key | Verified constant `1.0.0` | Yes | Yes | Must match `manifest.json` |
| `related_entity_id` | Excluded | Excluded (`100%` null) | No | N/A | Always null |
| `text_value` | Excluded | Excluded from quantitative calculations | No | Yes | Deterministic template text |
| `record_type` / `source_name` / `source_record_id` / `stage` / `title` | Excluded | Metadata/identifiers excluded from analytical aggregation | No | Yes | Constant or redundant labels |

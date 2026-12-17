# Assistant Query Contract

## Supported Intents
`get_summary`, `get_ranking`, `compare_groups`, `get_aqi_distribution`, `explain_sample_weight`, `explain_result`, `explain_method`, `explain_limitation`, `get_data_freshness` (9 enabled; 7 disabled in `assistant/config/supported_intents.json`).

## Allowed Parameters

| Intent | Parameter | Type | Constraints / Default |
| --- | --- | --- | --- |
| `get_summary` | none | — | — |
| `get_ranking` | `group_level` | string | `country`, `city`, `station` (default `country`) |
| `get_ranking` | `direction` | string | `highest`, `lowest`, `extremes` (default `highest`) |
| `get_ranking` | `limit` | integer | min `1`, max `25` (default `5`; out-of-range clamped with note) |
| `compare_groups` | `group_level` | string | `country`, `city` |
| `compare_groups` | `group_a`, `group_b` | string | required; validated against 14 countries / 20 cities |
| `get_aqi_distribution` | `status_filter` | string | optional; 6 EPA tiers (`good` .. `hazardous`) |
| `explain_sample_weight` | none | — | — |
| `explain_result` | `result_id` or `record_id` | string | `^RES-\d{4}$` or `^AQ-\d{5}$` (at least one required) |
| `explain_method` | none | — | — |
| `explain_limitation` | none | — | — |
| `get_data_freshness` | none | — | — |

## Limits, Errors & Version Behaviour
- Max returned items: `25` | Max evidence refs: `10` | Max follow-ups: `3`
- Max question length: `500` chars (UI caps at 500; API accepts up to 2,000 so >500 returns structured `unsupported`) | Max excerpt: `300` chars
- Persistent memory: `False` | Max LLM turns: `0`
- Hard version/contract mismatch returns HTTP `503`; unexpected errors return safe HTTP `500`; out-of-scope returns HTTP `200` `status="unsupported"`; unsafe returns HTTP `200` `status="unsafe"` with zero retrieval.

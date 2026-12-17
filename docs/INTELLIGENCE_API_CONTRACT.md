# Intelligence API Contract
- **Pattern:** Pattern A — FastAPI Backend Adapter (`backend/intelligence/routes.py`, mounted on `main.py` at `/api/intelligence`). Phase 2 endpoints untouched.
- **Read-Only Sources:** `data-science/outputs/intelligence_results.json`, `intelligence_summary.json`, `validation_metrics.json`, `track_a_detailed_analysis.json`, `weak_case_review.json`

| Endpoint | Purpose | Status Codes |
| --- | --- | --- |
| `GET /api/intelligence/health` | Source & contract health | `200`, `503` |
| `GET /api/intelligence/metadata` | Versions, track, timestamps, freshness, filter options | `200`, `503` |
| `GET /api/intelligence/summary` | Executive summary, metadata, validation metrics | `200`, `503` |
| `GET /api/intelligence/breakdowns` | Countries, cities, AQI tiers, extreme stations, weak cases | `200`, `503` |
| `GET /api/intelligence/results` | Filtered, sorted, paginated results (`result_type`, `result_category`, `group_key`, `metric_name`, `entity_id`, `period_start`, `period_end`, `quality_status`, `search`, `sort_by`, `sort_order`, `page`, `page_size`) | `200`, `400`, `503` |
| `GET /api/intelligence/results/{result_id}` | Single result with evidence and limitation | `200`, `404`, `503` |

- **Contract & Validation:** Requires non-empty mandatory strings, allowed `quality_status` (`validated`, `conditional`, `rejected`), unique `result_id`, matching versions/counts, valid ISO timestamps. `entity_id` accepts `string|int|null` and `evidence[].contribution` accepts `string|number|boolean|null`.
- **Freshness & Caching:** 30-day static snapshot window with matching `expected_data_version=1.0.0`, `expected_method_version=1.0.0`, and matching summary/result timestamps. Frontend fetches with `cache: "no-store"`.
- **Security:** Read-only GET endpoints; no canonical CSV download; no secrets exposed.

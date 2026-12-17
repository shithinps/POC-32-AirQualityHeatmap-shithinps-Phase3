# Intelligence Integration Mapping

| Post #3 Output Source | API Field | UI Component | Display Rule | Failure Behaviour |
| --- | --- | --- | --- | --- |
| `intelligence_summary.json -> approved_track` | `metadata.approved_track` | `IntelligenceHeader`, `MethodologyPanel` | Exact track label | Reject (HTTP 503 / error state) |
| `intelligence_summary.json -> data_version, method_version, generated_at` | `metadata.*` | `DataFreshnessBadge`, `PriorityOrExceptionTable`, `EvidencePanel` | Prefix `v`/`d:`/`m:`, UTC ISO time | Fail on mismatch; stale banner if unexpected |
| `intelligence_summary.json -> key_findings[], priority_items[]` | `summary.*` | `KeyFindingsPanel` | Grounded text `F1..Fn` and rank cards | Safe error state if missing |
| `intelligence_summary.json -> important_limitations[]` | `summary.important_limitations[]` | `LimitationsPanel` | Always visible amber warning cards | Safe error state if missing |
| `validation_metrics.json -> baseline_comparison` | `baseline_comparison` | `IntelligenceSummaryCards`, `PrimaryIntelligenceView`, `MethodologyPanel` | Global `78.7` vs equal-country `69.49` (delta `+9.21`) | Reject mismatched top country/city |
| `validation_metrics.json -> ranking_stability` | `ranking_stability` | `IntelligenceSummaryCards`, `MethodologyPanel` | Spearman mean/median `1.0`, trimmed `0.9956` | Fail contract if != PASS |
| `intelligence_results.json[]` | `items[]` / `item` | `PriorityOrExceptionTable` | Server-filtered, sorted, paginated | Reject duplicate IDs, bad statuses, missing strings |
| `intelligence_results.json[] -> evidence[], limitation` | `item.evidence[]`, `item.limitation` | `EvidencePanel` | `factor`, `value`, `contribution` + limitation | Reject malformed evidence |
| `track_a_detailed_analysis.json -> analysis.*` | `breakdowns.*` | `PrimaryIntelligenceView` | 14 countries, 20 cities, 6 AQI tiers (explicit absent `hazardous`), extreme stations | Warn if `n < min_group_size_threshold` |
| `weak_case_review.json -> weak_cases[]` | `breakdowns.weak_cases[]` | `LimitationsPanel` | Case ID, scope, concern, control (5 cases) | Reject version mismatch |

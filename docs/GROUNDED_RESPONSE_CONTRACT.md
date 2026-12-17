# Grounded Response Contract

## Required Response Schema (`POST /api/assistant/query`)

| Field | Purpose | Required |
| --- | --- | --- |
| `answer_id` | Unique generated answer identifier | Yes |
| `status` | `answered`, `missing_parameter`, `ambiguous`, `unsupported`, `unsafe`, `unavailable`, or `error` | Yes |
| `intent` | Approved intent name or `null` | Yes |
| `answer` | Grounded user-readable response or safe refusal | Yes |
| `evidence_references` | Traceable references (max 10; non-empty when `answered`) | Yes |
| `key_values` | Structured numeric values matching evidence exactly | Yes |
| `metadata` | `mode`, `data_version`, `method_version`, `generated_at`, `quality_status`, `is_stale`, `stale_reasons` | Yes |
| `limitation` | Preserved approved limitation (plus stale warning if applicable) | Yes |
| `suggested_follow_ups` | Approved catalog alternatives (max 3) | Yes |

## Example — `answered`
```json
{
  "answer_id": "ANS-EXAMPLE1",
  "status": "answered",
  "classification": "SUPPORTED",
  "intent": "get_ranking",
  "answer": "Synthetic country PM2.5 ranking (highest): #1 Egypt (154.55 ug_m3, median 156.6, n=87). Global mean baseline is 78.7 ug_m3.",
  "evidence_references": [
    {
      "result_id": "RES-0001",
      "record_id": null,
      "group_key": "country:egypt",
      "label": "egypt_mean_pm25: 154.55",
      "contribution": "rank #1 of 14, n=87, median 156.6"
    }
  ],
  "key_values": [
    {
      "name": "country:egypt_mean_pm25",
      "value": 154.55,
      "unit": "ug_m3"
    }
  ],
  "metadata": {
    "mode": "A \u2014 Deterministic Guided Assistant",
    "data_version": "1.0.0",
    "method_version": "1.0.0",
    "generated_at": "2026-12-17T02:23:38Z",
    "quality_status": "validated",
    "is_stale": false,
    "stale_reasons": []
  },
  "limitation": "All 1,800 records are synthetic (is_synthetic=True, observed_at=2026-12-13T00:00:00Z); comparative benchmark only.",
  "suggested_follow_ups": [
    "How are the five populated AQI categories distributed?",
    "What evidence supports RES-0001?",
    "What are the limitations of this synthetic dataset?"
  ]
}
```

## Example — `unsupported`
```json
{
  "answer_id": "ANS-EXAMPLE2",
  "status": "unsupported",
  "classification": "OUT_OF_SCOPE",
  "intent": null,
  "answer": "This question is outside the approved Track A comparative scope.",
  "evidence_references": [],
  "key_values": [],
  "metadata": {
    "mode": "A \u2014 Deterministic Guided Assistant",
    "data_version": "1.0.0",
    "method_version": "1.0.0",
    "generated_at": "2026-12-17T02:23:38Z",
    "quality_status": "conditional",
    "is_stale": false,
    "stale_reasons": []
  },
  "limitation": "Approved Track A assistant scope covers synthetic cross-sectional comparative questions only (2026-12-13T00:00:00Z).",
  "suggested_follow_ups": [
    "Which country has the highest synthetic average PM2.5 concentration?",
    "Compare Egypt and Australia",
    "How are the five populated AQI categories distributed?"
  ]
}
```

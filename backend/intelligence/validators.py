from datetime import datetime, timezone
from typing import Any

QUALITY_STATUSES = {"validated", "conditional", "rejected"}
REQUIRED_RESULT_KEYS = {
    "result_id", "result_type", "record_id", "entity_id", "group_key",
    "period_start", "period_end", "metric_name", "result_value", "result_unit",
    "result_category", "priority_rank", "finding", "evidence",
    "method_version", "data_version", "generated_at", "quality_status", "limitation",
}
REQUIRED_STRING_FIELDS = (
    "result_id", "result_type", "metric_name", "finding",
    "method_version", "data_version", "generated_at", "quality_status", "limitation",
)
REQUIRED_SUMMARY_KEYS = {
    "project_id", "project_title", "approved_track", "data_version",
    "method_version", "result_count", "key_findings", "priority_items",
    "validation_result", "important_limitations", "generated_at",
}


class IntelligenceContractError(ValueError):
    """Raised when Post #3 intelligence outputs fail the output contract."""


def parse_iso_utc(value: Any, label: str = "generated_at") -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise IntelligenceContractError(f"Invalid {label}: expected non-empty ISO timestamp string")
    raw = value.strip()
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(raw)
    except ValueError as exc:
        raise IntelligenceContractError(f"Invalid {label} ISO timestamp: {value}") from exc
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def validate_evidence_item(item: Any, result_id: str, idx: int) -> None:
    if not isinstance(item, dict):
        raise IntelligenceContractError(f"{result_id}: evidence[{idx}] must be an object")
    factor = item.get("factor")
    if not isinstance(factor, str) or not factor.strip():
        raise IntelligenceContractError(f"{result_id}: evidence[{idx}].factor must be a non-empty string")
    val = item.get("value")
    if val is not None and not isinstance(val, (str, int, float, bool)):
        raise IntelligenceContractError(f"{result_id}: evidence[{idx}].value has unsupported type")
    contrib = item.get("contribution")
    if contrib is not None and not isinstance(contrib, (str, int, float, bool)):
        raise IntelligenceContractError(f"{result_id}: evidence[{idx}].contribution has unsupported type")
    src = item.get("source_record_id")
    if src is not None and not isinstance(src, (str, int)):
        raise IntelligenceContractError(f"{result_id}: evidence[{idx}].source_record_id has unsupported type")


def validate_result_item(item: Any) -> dict[str, Any]:
    if not isinstance(item, dict):
        raise IntelligenceContractError("Intelligence result item must be an object")
    missing = REQUIRED_RESULT_KEYS - set(item.keys())
    if missing:
        raise IntelligenceContractError(
            f"{item.get('result_id', 'unknown')}: missing required fields {sorted(missing)}"
        )
    for field in REQUIRED_STRING_FIELDS:
        if not isinstance(item[field], str) or not item[field].strip():
            raise IntelligenceContractError(
                f"{item.get('result_id', 'unknown')}: invalid required string field '{field}'"
            )
    rid = item["result_id"]
    if item["quality_status"] not in QUALITY_STATUSES:
        raise IntelligenceContractError(f"{rid}: unsupported quality_status '{item['quality_status']}'")
    if item["record_id"] is not None and not isinstance(item["record_id"], str):
        raise IntelligenceContractError(f"{rid}: record_id must be string or null")
    if item["entity_id"] is not None and not isinstance(item["entity_id"], (str, int)):
        raise IntelligenceContractError(f"{rid}: entity_id must be string, integer, or null")
    if item["result_value"] is not None and (
        isinstance(item["result_value"], bool) or not isinstance(item["result_value"], (int, float))
    ):
        raise IntelligenceContractError(f"{rid}: result_value must be numeric or null")
    if item["priority_rank"] is not None and (
        isinstance(item["priority_rank"], bool) or not isinstance(item["priority_rank"], int)
    ):
        raise IntelligenceContractError(f"{rid}: priority_rank must be integer or null")
    parse_iso_utc(item["generated_at"], f"{rid}.generated_at")
    if not isinstance(item["evidence"], list):
        raise IntelligenceContractError(f"{rid}: evidence must be an array")
    for idx, ev in enumerate(item["evidence"]):
        validate_evidence_item(ev, rid, idx)
    return item


def validate_summary(summary: Any) -> dict[str, Any]:
    if not isinstance(summary, dict):
        raise IntelligenceContractError("intelligence_summary.json must be an object")
    missing = REQUIRED_SUMMARY_KEYS - set(summary.keys())
    if missing:
        raise IntelligenceContractError(f"Summary missing required keys: {sorted(missing)}")
    if not isinstance(summary["result_count"], int) or isinstance(summary["result_count"], bool):
        raise IntelligenceContractError("Summary result_count must be an integer")
    parse_iso_utc(summary["generated_at"], "summary.generated_at")
    if not isinstance(summary["key_findings"], list) or not isinstance(summary["important_limitations"], list):
        raise IntelligenceContractError("Summary key_findings and important_limitations must be arrays")
    return summary


def validate_package(
    summary: Any,
    results: Any,
    validation_metrics: Any,
    expected_data_version: str | None = None,
    expected_method_version: str | None = None,
    freshness_window_days: int = 30,
    now_utc: datetime | None = None,
) -> dict[str, Any]:
    valid_summary = validate_summary(summary)
    if not isinstance(results, list):
        raise IntelligenceContractError("intelligence_results.json must be a JSON array")
    if not isinstance(validation_metrics, dict):
        raise IntelligenceContractError("validation_metrics.json must be a JSON object")

    seen_ids: set[str] = set()
    valid_results: list[dict[str, Any]] = []
    for raw in results:
        item = validate_result_item(raw)
        rid = item["result_id"]
        if rid in seen_ids:
            raise IntelligenceContractError(f"Duplicate result_id detected: {rid}")
        seen_ids.add(rid)
        valid_results.append(item)

    if valid_summary["result_count"] != len(valid_results):
        raise IntelligenceContractError(
            f"Summary result_count ({valid_summary['result_count']}) != results length ({len(valid_results)})"
        )

    s_dv = valid_summary["data_version"]
    s_mv = valid_summary["method_version"]
    s_dt = parse_iso_utc(valid_summary["generated_at"], "summary.generated_at")

    stale_reasons: list[str] = []
    if validation_metrics.get("data_version") != s_dv:
        raise IntelligenceContractError(
            f"data_version mismatch: summary={s_dv} vs validation_metrics={validation_metrics.get('data_version')}"
        )
    if validation_metrics.get("method_version") != s_mv:
        raise IntelligenceContractError(
            f"method_version mismatch: summary={s_mv} vs validation_metrics={validation_metrics.get('method_version')}"
        )

    result_timestamps = set()
    for item in valid_results:
        if item["data_version"] != s_dv:
            raise IntelligenceContractError(
                f"{item['result_id']}: data_version '{item['data_version']}' != summary '{s_dv}'"
            )
        if item["method_version"] != s_mv:
            raise IntelligenceContractError(
                f"{item['result_id']}: method_version '{item['method_version']}' != summary '{s_mv}'"
            )
        result_timestamps.add(item["generated_at"])

    if expected_data_version and s_dv != expected_data_version:
        stale_reasons.append(f"data_version '{s_dv}' differs from expected '{expected_data_version}'")
    if expected_method_version and s_mv != expected_method_version:
        stale_reasons.append(f"method_version '{s_mv}' differs from expected '{expected_method_version}'")
    if len(result_timestamps) != 1 or next(iter(result_timestamps), None) != valid_summary["generated_at"]:
        stale_reasons.append("Summary and result generated_at timestamps differ")

    current_time = now_utc or datetime.now(timezone.utc)
    age_days = max(0.0, (current_time - s_dt).total_seconds() / 86400.0)
    if age_days > freshness_window_days:
        stale_reasons.append(
            f"Generated snapshot is {age_days:.1f} days old (exceeds {freshness_window_days}-day rule)"
        )

    overall_quality = "conditional" if any(r["quality_status"] == "conditional" for r in valid_results) else "validated"
    if validation_metrics.get("validation_result") != "PASS":
        overall_quality = "rejected"

    return {
        "summary": valid_summary,
        "results": valid_results,
        "validation_metrics": validation_metrics,
        "overall_quality_status": overall_quality,
        "is_stale": len(stale_reasons) > 0,
        "stale_reasons": stale_reasons,
        "age_days": round(age_days, 2),
        "freshness_window_days": freshness_window_days,
        "results_generated_at": next(iter(sorted(result_timestamps)), None),
    }

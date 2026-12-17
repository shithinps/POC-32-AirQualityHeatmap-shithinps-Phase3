import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

LOG_PATH = Path(__file__).resolve().parents[1] / "logs" / "validation.jsonl"


def log_validation_event(
    *,
    intent: str | None,
    parameter_names: list[str],
    status: str,
    classification: str,
    query_function: str | None,
    result_count: int,
    data_version: str | None,
    method_version: str | None,
    latency_ms: float,
    validation_outcome: str,
    error_category: str | None = None,
    log_path: Path | None = None,
) -> dict[str, Any]:
    """Record non-sensitive validation telemetry only (never questions, secrets, or records)."""
    entry = {
        "request_id": f"REQ-{uuid.uuid4().hex[:10].upper()}",
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "intent": intent,
        "parameter_names": sorted(parameter_names),
        "status": status,
        "classification": classification,
        "query_function": query_function,
        "result_count": result_count,
        "data_version": data_version,
        "method_version": method_version,
        "latency_ms": round(latency_ms, 2),
        "validation_outcome": validation_outcome,
        "error_category": error_category,
    }
    target = log_path or LOG_PATH
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError:
        pass
    return entry

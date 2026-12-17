from typing import Any

from assistant.queries.data_loader import load_policy


def build_evidence_package(query_result: dict[str, Any], parameter_notes: list[str] | None = None) -> dict[str, Any]:
    limits = load_policy()["limits"]
    max_ev = int(limits["max_evidence_references"])
    raw_ev = list(query_result.get("evidence") or [])[:max_ev]
    meta = dict(query_result.get("metadata") or {})

    limitation = query_result.get("limitation") or (
        "All 1,800 records are synthetic (is_synthetic=True); comparative benchmark only."
    )
    if meta.get("is_stale"):
        reasons = "; ".join(meta.get("stale_reasons") or ["version/timestamp drift detected"])
        limitation = f"{limitation} STALE/VERSION WARNING: {reasons}."

    return {
        "intent": query_result["intent"],
        "query_function": query_result["query_function"],
        "parameters": query_result.get("parameters", {}),
        "parameter_notes": parameter_notes or [],
        "answer_data": query_result.get("answer_data", {}),
        "evidence": raw_ev,
        "metadata": meta,
        "limitation": limitation,
        "unsupported_use_warning": query_result.get(
            "unsupported_use_warning",
            "Do not use for real-world health advisories, forecasting, or physical mitigation.",
        ),
    }

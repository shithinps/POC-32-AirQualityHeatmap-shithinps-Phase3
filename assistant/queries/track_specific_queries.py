from typing import Any

from .data_loader import AssistantDataRepository, format_display
from .summary_queries import STANDARD_LIMITATION, _base_meta


def get_aqi_distribution(repo: AssistantDataRepository, params: dict[str, Any]) -> dict[str, Any]:
    b = repo.load_bundle()
    bd = b["breakdowns"]
    status_filter = params.get("status_filter")
    res_by_group = {r["group_key"]: r for r in b["results"] if r.get("group_key")}
    rows = bd["status_comparisons"]
    if status_filter:
        rows = [r for r in rows if r["status"] == status_filter]
    populated = [r for r in bd["status_comparisons"] if r["present_in_snapshot"] and r["record_count"] > 0]
    absent = [r for r in bd["status_comparisons"] if not r["present_in_snapshot"] or r["record_count"] == 0]

    evidence = []
    for r in rows:
        res = res_by_group.get(f"aqi_status:{r['status']}")
        evidence.append({
            "result_id": res["result_id"] if res else None,
            "group_key": f"aqi_status:{r['status']}",
            "factor": r["status"],
            "value": r["record_count"],
            "contribution": f"{r['share_pct']}% of snapshot ({'present' if r['present_in_snapshot'] else 'absent/conditional'})",
        })

    meta = _base_meta(b["metadata"])
    if status_filter == "hazardous":
        meta["quality_status"] = "conditional"

    return {
        "intent": "get_aqi_distribution",
        "query_function": "get_aqi_distribution",
        "parameters": {"status_filter": status_filter} if status_filter else {},
        "answer_data": {
            "total_records": bd["baseline"]["total_records"],
            "populated_count": len(populated),
            "absent_tiers": [r["status"] for r in absent],
            "status_filter": status_filter,
            "tiers": [
                {
                    **r,
                    "label": format_display(r["status"]),
                    "result_id": res_by_group.get(f"aqi_status:{r['status']}", {}).get("result_id"),
                    "quality_status": res_by_group.get(f"aqi_status:{r['status']}", {}).get("quality_status", "validated"),
                }
                for r in rows
            ],
        },
        "evidence": evidence[:10],
        "metadata": meta,
        "limitation": (
            f"{STANDARD_LIMITATION} Absent tier(s): {', '.join(r['status'] for r in absent) or 'none'} "
            "(0 records, quality_status='conditional')."
        ),
        "unsupported_use_warning": "EPA AQI labels are derived deterministically from synthetic PM2.5 values and are not live health alerts.",
    }


def explain_sample_weight(repo: AssistantDataRepository, params: dict[str, Any]) -> dict[str, Any]:
    b = repo.load_bundle()
    bd = b["breakdowns"]
    vm = b["validation_metrics"]
    bc = vm["baseline_comparison"]
    india = next(r for r in bd["country_comparisons"] if r["country"] == bc["largest_sample_country"])
    egypt = next(r for r in bd["country_comparisons"] if r["country"] == bc["top_country_by_mean"])
    china = next(r for r in bd["country_comparisons"] if r["country"] == "china")
    wc01 = next((w for w in bd["weak_cases"] if w["case_id"] == "WC-01"), None)

    evidence = [
        {"result_id": "RES-0003", "group_key": "country:india", "factor": "india_station_count", "value": india["record_count"], "contribution": f"{india['record_share_pct']}% of 1,800 stations across 7 cities"},
        {"result_id": "RES-0003", "group_key": "country:india", "factor": "india_pm25_mass_share_pct", "value": india["pm25_mass_share_pct"], "contribution": f"total PM2.5 sum {india['total_pm25']} ug_m3; mean {india['mean_pm25']} (rank #{india['mean_rank']})"},
        {"result_id": "RES-0001", "group_key": "country:egypt", "factor": "egypt_pm25_mass_share_pct", "value": egypt["pm25_mass_share_pct"], "contribution": f"n={egypt['record_count']} ({egypt['record_share_pct']}% of stations); mean {egypt['mean_pm25']} (rank #{egypt['mean_rank']})"},
        {"result_id": "RES-0002", "group_key": "country:china", "factor": "china_pm25_mass_share_pct", "value": china["pm25_mass_share_pct"], "contribution": f"n={china['record_count']} ({china['record_share_pct']}% of stations); mean {china['mean_pm25']} (rank #{china['mean_rank']})"},
        {"result_id": None, "group_key": "baseline_weighting", "factor": "weighted_vs_equal_country_mean_delta", "value": bc["weighted_vs_equal_country_mean_delta"], "contribution": f"record-weighted {bc['baseline_global_mean_pm25']} vs equal-weighted {bc['equal_weighted_14_country_mean_pm25']}"},
    ]

    return {
        "intent": "explain_sample_weight",
        "query_function": "explain_sample_weight",
        "parameters": params,
        "answer_data": {
            "india": india,
            "egypt": egypt,
            "china": china,
            "baseline_comparison": bc,
            "weak_case_id": wc01["case_id"] if wc01 else "WC-01",
            "total_records": bd["baseline"]["total_records"],
        },
        "evidence": evidence,
        "metadata": _base_meta(b["metadata"]),
        "limitation": (
            f"{STANDARD_LIMITATION} Raw total PM2.5 mass conflates station count with pollution intensity; "
            "primary rankings use per-station mean and median."
        ),
        "unsupported_use_warning": "Never rank countries by raw PM2.5 sum without normalizing for unequal station counts.",
    }

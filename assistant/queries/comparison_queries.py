from typing import Any

from .data_loader import AssistantDataRepository, format_display
from .summary_queries import STANDARD_LIMITATION, _base_meta


def compare_groups(repo: AssistantDataRepository, params: dict[str, Any]) -> dict[str, Any]:
    group_level = params["group_level"]
    key_a = params["group_a"]
    key_b = params["group_b"]
    b = repo.load_bundle()
    bd = b["breakdowns"]
    res_by_group = {r["group_key"]: r for r in b["results"] if r.get("group_key")}

    if group_level == "country":
        lookup = {r["country"]: r for r in bd["country_comparisons"]}
        rank_key = "mean_rank"
        total_groups = len(lookup)
    else:
        lookup = {r["city"]: r for r in bd["city_comparisons"]}
        rank_key = "city_rank"
        total_groups = len(lookup)

    row_a = lookup.get(key_a)
    row_b = lookup.get(key_b)
    if not row_a or not row_b:
        return {
            "intent": "compare_groups",
            "query_function": "compare_groups",
            "parameters": params,
            "answer_data": {"found": False, "missing": [k for k, r in [(key_a, row_a), (key_b, row_b)] if not r]},
            "evidence": [],
            "metadata": _base_meta(b["metadata"]),
            "limitation": STANDARD_LIMITATION,
        }

    mean_diff = round(row_a["mean_pm25"] - row_b["mean_pm25"], 2)
    higher = row_a if row_a["mean_pm25"] >= row_b["mean_pm25"] else row_b
    higher_key = key_a if higher is row_a else key_b
    lower_key = key_b if higher is row_a else key_a
    abs_diff = round(abs(mean_diff), 2)

    res_a = res_by_group.get(f"{group_level}:{key_a}")
    res_b = res_by_group.get(f"{group_level}:{key_b}")

    evidence = [
        {
            "result_id": res_a["result_id"] if res_a else None,
            "group_key": f"{group_level}:{key_a}",
            "factor": f"{key_a}_mean_pm25",
            "value": row_a["mean_pm25"],
            "contribution": f"rank #{row_a[rank_key]} of {total_groups}, n={row_a['record_count']}, median {row_a['median_pm25']}",
        },
        {
            "result_id": res_b["result_id"] if res_b else None,
            "group_key": f"{group_level}:{key_b}",
            "factor": f"{key_b}_mean_pm25",
            "value": row_b["mean_pm25"],
            "contribution": f"rank #{row_b[rank_key]} of {total_groups}, n={row_b['record_count']}, median {row_b['median_pm25']}",
        },
        {
            "result_id": None,
            "group_key": f"{group_level}:{higher_key}_vs_{lower_key}",
            "factor": "mean_spread_ug_m3",
            "value": abs_diff,
            "contribution": f"{format_display(higher_key)} higher than {format_display(lower_key)}",
        },
    ]

    return {
        "intent": "compare_groups",
        "query_function": "compare_groups",
        "parameters": params,
        "answer_data": {
            "found": True,
            "group_level": group_level,
            "total_groups": total_groups,
            "global_mean_pm25": bd["baseline"]["overall_mean_pm25"],
            "group_a": {"key": key_a, "label": format_display(key_a), "rank": row_a[rank_key], "mean_pm25": row_a["mean_pm25"], "median_pm25": row_a["median_pm25"], "record_count": row_a["record_count"], "gap_vs_global_mean": row_a["gap_vs_global_mean"], "result_id": res_a["result_id"] if res_a else None},
            "group_b": {"key": key_b, "label": format_display(key_b), "rank": row_b[rank_key], "mean_pm25": row_b["mean_pm25"], "median_pm25": row_b["median_pm25"], "record_count": row_b["record_count"], "gap_vs_global_mean": row_b["gap_vs_global_mean"], "result_id": res_b["result_id"] if res_b else None},
            "higher_label": format_display(higher_key),
            "lower_label": format_display(lower_key),
            "abs_mean_diff": abs_diff,
        },
        "evidence": evidence,
        "metadata": _base_meta(b["metadata"]),
        "limitation": STANDARD_LIMITATION,
        "unsupported_use_warning": "Sample sizes vary across countries; interpret per-station means alongside station counts.",
    }

from typing import Any

from .data_loader import AssistantDataRepository, format_display
from .summary_queries import STANDARD_LIMITATION, _base_meta


def _index_results(results: list[dict[str, Any]]) -> tuple[dict[str, dict], dict[str, dict]]:
    by_group = {}
    by_entity = {}
    for r in results:
        if r.get("group_key"):
            by_group[r["group_key"]] = r
        if r.get("metric_name") == "station_pm25" and r.get("entity_id") is not None:
            by_entity[str(r["entity_id"])] = r
    return by_group, by_entity


def get_ranking(repo: AssistantDataRepository, params: dict[str, Any]) -> dict[str, Any]:
    group_level = params.get("group_level", "country")
    direction = params.get("direction", "highest")
    limit = max(1, min(int(params.get("limit", 5)), 25))
    b = repo.load_bundle()
    bd = b["breakdowns"]
    by_group, by_entity = _index_results(b["results"])

    items: list[dict[str, Any]] = []
    evidence: list[dict[str, Any]] = []

    if group_level == "country":
        rows = list(bd["country_comparisons"])
        if direction == "highest":
            selected = rows[:limit]
        elif direction == "lowest":
            selected = list(reversed(rows[-limit:]))
        else:
            selected = [rows[0], rows[-1]]
        for r in selected:
            res = by_group.get(f"country:{r['country']}")
            rid = res["result_id"] if res else None
            entry = {
                "result_id": rid,
                "group_key": f"country:{r['country']}",
                "label": format_display(r["country"]),
                "rank": r["mean_rank"],
                "mean_pm25": r["mean_pm25"],
                "median_pm25": r["median_pm25"],
                "record_count": r["record_count"],
                "gap_vs_global_mean": r["gap_vs_global_mean"],
                "pm25_mass_share_pct": r["pm25_mass_share_pct"],
            }
            items.append(entry)
            evidence.append({
                "result_id": rid,
                "group_key": entry["group_key"],
                "factor": f"{r['country']}_mean_pm25",
                "value": r["mean_pm25"],
                "contribution": f"rank #{r['mean_rank']} of {len(rows)}, n={r['record_count']}, median {r['median_pm25']}",
            })
        total_available = len(rows)

    elif group_level == "city":
        rows = list(bd["city_comparisons"])
        if direction == "highest":
            selected = rows[:limit]
        elif direction == "lowest":
            selected = list(reversed(rows[-limit:]))
        else:
            selected = [rows[0], rows[-1]]
        for r in selected:
            res = by_group.get(f"city:{r['city']}")
            rid = res["result_id"] if res else None
            entry = {
                "result_id": rid,
                "group_key": f"city:{r['city']}",
                "label": f"{format_display(r['city'])} ({format_display(r['country'])})",
                "country": r["country"],
                "rank": r["city_rank"],
                "mean_pm25": r["mean_pm25"],
                "median_pm25": r["median_pm25"],
                "record_count": r["record_count"],
                "gap_vs_global_mean": r["gap_vs_global_mean"],
            }
            items.append(entry)
            evidence.append({
                "result_id": rid,
                "group_key": entry["group_key"],
                "factor": f"{r['city']}_mean_pm25",
                "value": r["mean_pm25"],
                "contribution": f"rank #{r['city_rank']} of {len(rows)}, {format_display(r['country'])}, n={r['record_count']}",
            })
        total_available = len(rows)

    else:
        top_s = list(bd["top_stations"])
        bot_s = list(bd["bottom_stations"])
        if direction == "highest":
            selected = top_s[:limit]
        elif direction == "lowest":
            selected = bot_s[:limit]
        else:
            selected = [top_s[0], bot_s[0]]
        for s in selected:
            res = by_entity.get(str(s["entity_id"]))
            rid = res["result_id"] if res else None
            entry = {
                "result_id": rid,
                "record_id": s["record_id"],
                "entity_id": s["entity_id"],
                "group_key": f"station:{s['category']}:{s['subcategory']}",
                "label": f"{s['record_id']} (#{s['entity_id']}, {format_display(s['subcategory'])}, {format_display(s['category'])})",
                "pm25": s["metric_value"],
                "status": s["status"],
                "city_mean_pm25": s["city_mean_pm25"],
                "gap_vs_city_mean": s["gap_vs_city_mean"],
            }
            items.append(entry)
            evidence.append({
                "result_id": rid,
                "record_id": s["record_id"],
                "group_key": entry["group_key"],
                "factor": "station_pm25",
                "value": s["metric_value"],
                "contribution": f"{format_display(s['subcategory'])}, {format_display(s['category'])} (vs city mean {s['city_mean_pm25']})",
            })
        total_available = len(top_s) if direction == "highest" else len(bot_s) if direction == "lowest" else len(top_s) + len(bot_s)

    return {
        "intent": "get_ranking",
        "query_function": "get_ranking",
        "parameters": {"group_level": group_level, "direction": direction, "limit": limit},
        "answer_data": {
            "group_level": group_level,
            "direction": direction,
            "requested_limit": limit,
            "returned_count": len(items),
            "total_available": total_available,
            "global_mean_pm25": bd["baseline"]["overall_mean_pm25"],
            "items": items,
        },
        "evidence": evidence[:10],
        "metadata": _base_meta(b["metadata"]),
        "limitation": STANDARD_LIMITATION,
        "unsupported_use_warning": "Rankings reflect synthetic per-station benchmarking and are not real-world regulatory ratings.",
    }

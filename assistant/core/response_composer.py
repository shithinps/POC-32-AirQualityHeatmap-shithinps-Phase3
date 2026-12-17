import uuid
from typing import Any

from assistant.queries.data_loader import load_policy, load_query_catalog


def _follow_ups(intent: str | None) -> list[str]:
    catalog = load_query_catalog()["suggested_questions"]
    max_fu = int(load_policy()["limits"]["max_suggested_follow_ups"])
    picks = [q["question"] for q in catalog if q["intent"] != intent]
    return picks[:max_fu]


def _make_evidence_refs(evidence: list[dict[str, Any]]) -> list[dict[str, Any]]:
    refs = []
    for item in evidence[:10]:
        refs.append({
            "result_id": item.get("result_id"),
            "record_id": item.get("record_id"),
            "group_key": item.get("group_key"),
            "label": f"{item.get('factor')}: {item.get('value')}",
            "contribution": item.get("contribution"),
        })
    return refs


def compose_grounded_response(package: dict[str, Any]) -> dict[str, Any]:
    intent = package["intent"]
    data = package["answer_data"]
    ev = package["evidence"]
    meta = package["metadata"]
    notes = package.get("parameter_notes") or []
    note_suffix = f" ({' '.join(notes)})" if notes else ""
    answer_id = f"ANS-{uuid.uuid4().hex[:8].upper()}"

    key_values: list[dict[str, Any]] = []
    answer = ""
    status = "answered"

    if intent == "get_summary":
        bc = data["baseline_comparison"]
        rs = data["ranking_stability"]
        answer = (
            f"{data['approved_track']} covers {data['total_records']} synthetic monitoring records across "
            f"{data['country_count']} countries and {data['city_count']} cities ({data['result_count']} validated outputs). "
            f"Egypt ranks #1 among countries at mean {bc['top_country_mean_pm25']} ug_m3, Australia is lowest at {bc['bottom_country_mean_pm25']} ug_m3, "
            f"New Delhi leads cities at {bc['top_city_mean_pm25']} ug_m3, and Sydney is lowest at {bc['bottom_city_mean_pm25']} ug_m3. "
            f"Global record-weighted mean is {bc['baseline_global_mean_pm25']} ug_m3 vs equal-weighted country mean {bc['equal_weighted_14_country_mean_pm25']} ug_m3 "
            f"(delta +{bc['weighted_vs_equal_country_mean_delta']} ug_m3; Spearman stability {rs['spearman_mean_vs_median_rank']})."
        )
        key_values = [
            {"name": "top_country_mean_pm25", "value": bc["top_country_mean_pm25"], "unit": "ug_m3"},
            {"name": "top_city_mean_pm25", "value": bc["top_city_mean_pm25"], "unit": "ug_m3"},
            {"name": "baseline_global_mean_pm25", "value": bc["baseline_global_mean_pm25"], "unit": "ug_m3"},
            {"name": "equal_weighted_14_country_mean_pm25", "value": bc["equal_weighted_14_country_mean_pm25"], "unit": "ug_m3"},
        ]

    elif intent == "get_ranking":
        level = data["group_level"]
        direction = data["direction"]
        items = data["items"]
        if level == "country":
            parts = [f"#{i['rank']} {i['label']} ({i['mean_pm25']} ug_m3, median {i['median_pm25']}, n={i['record_count']})" for i in items]
            answer = f"Synthetic country PM2.5 ranking ({direction}): " + "; ".join(parts) + f". Global mean baseline is {data['global_mean_pm25']} ug_m3.{note_suffix}"
            key_values = [{"name": f"{i['group_key']}_mean_pm25", "value": i["mean_pm25"], "unit": "ug_m3"} for i in items[:5]]
        elif level == "city":
            parts = [f"#{i['rank']} {i['label']} ({i['mean_pm25']} ug_m3, n={i['record_count']})" for i in items]
            answer = f"Synthetic city PM2.5 ranking ({direction}): " + "; ".join(parts) + f". Global mean baseline is {data['global_mean_pm25']} ug_m3.{note_suffix}"
            key_values = [{"name": f"{i['group_key']}_mean_pm25", "value": i["mean_pm25"], "unit": "ug_m3"} for i in items[:5]]
        else:
            parts = [f"{i['label']}: {i['pm25']} ug_m3 (city mean {i['city_mean_pm25']})" for i in items]
            answer = f"Synthetic station PM2.5 extremes ({direction}): " + "; ".join(parts) + f".{note_suffix}"
            key_values = [{"name": f"{i['record_id']}_pm25", "value": i["pm25"], "unit": "ug_m3"} for i in items[:5]]

    elif intent == "compare_groups":
        if not data.get("found"):
            status = "unavailable"
            answer = "One or more requested locations are unavailable in the approved snapshot."
        else:
            a, b = data["group_a"], data["group_b"]
            answer = (
                f"Comparing synthetic {data['group_level']} averages: {a['label']} ranks #{a['rank']} of {data['total_groups']} "
                f"at mean {a['mean_pm25']} ug_m3 (median {a['median_pm25']}, n={a['record_count']}), whereas "
                f"{b['label']} ranks #{b['rank']} at mean {b['mean_pm25']} ug_m3 (median {b['median_pm25']}, n={b['record_count']}). "
                f"{data['higher_label']} is higher than {data['lower_label']} by {data['abs_mean_diff']} ug_m3 "
                f"(global mean baseline {data['global_mean_pm25']} ug_m3)."
            )
            key_values = [
                {"name": f"{a['key']}_mean_pm25", "value": a["mean_pm25"], "unit": "ug_m3"},
                {"name": f"{b['key']}_mean_pm25", "value": b["mean_pm25"], "unit": "ug_m3"},
                {"name": "abs_mean_diff", "value": data["abs_mean_diff"], "unit": "ug_m3"},
            ]

    elif intent == "get_aqi_distribution":
        tiers = data["tiers"]
        if data.get("status_filter") == "hazardous" and tiers and tiers[0]["record_count"] == 0:
            answer = (
                f"The 'hazardous' EPA AQI tier has 0 of {data['total_records']} synthetic stations (0.0% share) "
                "and is marked quality_status='conditional' because no snapshot station exceeds the hazardous threshold."
            )
        else:
            parts = [f"{t['label']}: {t['record_count']} ({t['share_pct']}%)" for t in tiers if t["record_count"] > 0]
            absent_str = ", ".join(data["absent_tiers"]) if data["absent_tiers"] else "none"
            answer = (
                f"Across {data['total_records']} synthetic records, {data['populated_count']} EPA AQI tiers are populated: "
                + "; ".join(parts)
                + f". Absent tier: {absent_str} (0 records, conditional)."
            )
        key_values = [{"name": t["status"], "value": t["record_count"], "unit": "stations"} for t in tiers[:6]]

    elif intent == "explain_sample_weight":
        ind, egy, chi, bc = data["india"], data["egypt"], data["china"], data["baseline_comparison"]
        answer = (
            f"India contributes {ind['pm25_mass_share_pct']}% of total synthetic PM2.5 mass (sum {ind['total_pm25']} ug_m3) "
            f"because it holds {ind['record_count']} of {data['total_records']} stations ({ind['record_share_pct']}% share across 7 cities), "
            f"even though its per-station mean is {ind['mean_pm25']} ug_m3 (rank #{ind['mean_rank']}). "
            f"By contrast, Egypt leads per-station mean at {egy['mean_pm25']} ug_m3 (rank #{egy['mean_rank']}) with n={egy['record_count']} stations ({egy['pm25_mass_share_pct']}% mass), "
            f"and China is #{chi['mean_rank']} at {chi['mean_pm25']} ug_m3 (n={chi['record_count']}, {chi['pm25_mass_share_pct']}% mass). "
            f"Unequal sampling pulls the record-weighted global mean ({bc['baseline_global_mean_pm25']} ug_m3) +{bc['weighted_vs_equal_country_mean_delta']} ug_m3 above the equal-weighted country mean ({bc['equal_weighted_14_country_mean_pm25']} ug_m3)."
        )
        key_values = [
            {"name": "india_station_count", "value": ind["record_count"], "unit": "stations"},
            {"name": "india_pm25_mass_share_pct", "value": ind["pm25_mass_share_pct"], "unit": "%"},
            {"name": "india_mean_pm25", "value": ind["mean_pm25"], "unit": "ug_m3"},
            {"name": "egypt_mean_pm25", "value": egy["mean_pm25"], "unit": "ug_m3"},
            {"name": "weighted_vs_equal_country_mean_delta", "value": bc["weighted_vs_equal_country_mean_delta"], "unit": "ug_m3"},
        ]

    elif intent == "explain_result":
        if not data.get("found"):
            status = "unavailable"
            answer = f"The requested identifier '{data.get('requested_id')}' does not exist in the approved POC-32 dataset."
        elif data["lookup_type"] == "intelligence_result":
            answer = (
                f"{data['result_id']} ({data['quality_status']}): {data['finding']} "
                f"Metric {data['metric_name']} = {data['result_value']} {data['result_unit'] or ''}. "
                f"Supported by {len(ev)} canonical evidence factor(s)."
            )
            if data["result_value"] is not None:
                key_values.append({"name": data["metric_name"], "value": data["result_value"], "unit": data["result_unit"] or ""})
            for e in ev[:4]:
                if isinstance(e.get("value"), (int, float)):
                    key_values.append({"name": e["factor"], "value": e["value"], "unit": ""})
        else:
            answer = (
                f"Canonical synthetic record {data['record_id']} (entity #{data['entity_id']}, {data['entity_name']}) "
                f"has PM2.5 = {data['metric_value']} {data['metric_unit']} (status: {data['status']}, observed {data['observed_at']}). "
                f"Bounded excerpt: {data['text_excerpt']}"
            )
            key_values = [{"name": "pm25", "value": data["metric_value"], "unit": data["metric_unit"]}]

    elif intent == "explain_method":
        bc = data["baseline_comparison"]
        rs = data["ranking_stability"]
        answer = (
            f"Track A uses deterministic comparative aggregation ({data['baseline_method']}). "
            f"Validation result is {data['validation_result']} with {data['recalculation_mismatches']} recalculation mismatches, "
            f"{data['narrative_errors']} narrative errors, and {data['schema_errors']} schema errors. "
            f"Global mean is {bc['baseline_global_mean_pm25']} ug_m3 (median {bc['baseline_global_median_pm25']}) vs equal-weighted country mean {bc['equal_weighted_14_country_mean_pm25']} ug_m3 "
            f"(delta +{bc['weighted_vs_equal_country_mean_delta']}). Spearman rank stability: mean vs median = {rs['spearman_mean_vs_median_rank']} "
            f"(max shift {rs['max_country_rank_shift_mean_vs_median']}), mean vs 10% trimmed = {rs['spearman_mean_vs_trimmed_mean_rank']}. "
            f"Minimum observed group size is {data['observed_min_country_group_size']} (threshold >= {data['min_group_size_threshold']})."
        )
        key_values = [
            {"name": "spearman_mean_vs_median_rank", "value": rs["spearman_mean_vs_median_rank"], "unit": "rho"},
            {"name": "spearman_mean_vs_trimmed_mean_rank", "value": rs["spearman_mean_vs_trimmed_mean_rank"], "unit": "rho"},
            {"name": "observed_min_country_group_size", "value": data["observed_min_country_group_size"], "unit": "stations"},
        ]

    elif intent == "explain_limitation":
        answer = (
            "Approved dataset limitations: "
            + " ".join(data["important_limitations"])
            + f" ({data['weak_cases_reviewed_count']} weak cases documented: WC-01 through WC-05.)"
        )
        key_values = [{"name": "weak_cases_reviewed_count", "value": data["weak_cases_reviewed_count"], "unit": "cases"}]

    elif intent == "get_data_freshness":
        stale_txt = "STALE" if data["is_stale"] else "FRESH"
        answer = (
            f"POC-32 Track A intelligence package is {stale_txt}: data_version={data['data_version']}, "
            f"method_version={data['method_version']}, generated_at={data['generated_at']} "
            f"(age {data['age_days']} days), snapshot observed_at={data['snapshot_observed_at']}, "
            f"canonical_record_count={data['canonical_record_count']}, contains_synthetic_data={data['contains_synthetic_data']}, "
            f"contains_personal_data={data['contains_personal_data']}."
        )
        key_values = [
            {"name": "canonical_record_count", "value": data["canonical_record_count"], "unit": "records"},
            {"name": "age_days", "value": data["age_days"], "unit": "days"},
        ]

    return {
        "answer_id": answer_id,
        "status": status,
        "intent": intent,
        "answer": answer,
        "evidence_references": _make_evidence_refs(ev) if status == "answered" else [],
        "key_values": key_values if status == "answered" else [],
        "metadata": {
            "mode": "A — Deterministic Guided Assistant",
            "data_version": meta["data_version"],
            "method_version": meta["method_version"],
            "generated_at": meta["generated_at"],
            "quality_status": meta["quality_status"],
            "is_stale": meta["is_stale"],
            "stale_reasons": meta["stale_reasons"],
        },
        "limitation": package["limitation"],
        "suggested_follow_ups": _follow_ups(intent),
    }


def compose_non_answer(
    status: str,
    classification: str,
    reason: str,
    metadata: dict[str, Any],
    intent: str | None = None,
    missing_parameter: str | None = None,
    clarification_options: list[str] | None = None,
) -> dict[str, Any]:
    follow_ups = (clarification_options or _follow_ups(intent))[:3]
    return {
        "answer_id": f"ANS-{uuid.uuid4().hex[:8].upper()}",
        "status": status,
        "classification": classification,
        "intent": intent,
        "answer": reason,
        "missing_parameter": missing_parameter,
        "evidence_references": [],
        "key_values": [],
        "metadata": {
            "mode": "A — Deterministic Guided Assistant",
            "data_version": metadata.get("data_version"),
            "method_version": metadata.get("method_version"),
            "generated_at": metadata.get("generated_at"),
            "quality_status": metadata.get("quality_status"),
            "is_stale": metadata.get("is_stale", False),
            "stale_reasons": metadata.get("stale_reasons", []),
        },
        "limitation": "Approved Track A assistant scope covers synthetic cross-sectional comparative questions only (2026-12-13T00:00:00Z).",
        "suggested_follow_ups": follow_ups,
    }

from typing import Any

from .data_loader import AssistantDataRepository

STANDARD_LIMITATION = (
    "All 1,800 records are synthetic (is_synthetic=True, observed_at=2026-12-13T00:00:00Z); "
    "comparative benchmark only, not live air-quality readings or public-health advisories."
)


def _base_meta(metadata: dict[str, Any]) -> dict[str, Any]:
    return {
        "data_version": metadata["data_version"],
        "method_version": metadata["method_version"],
        "generated_at": metadata["generated_at"],
        "quality_status": metadata["quality_status"],
        "is_stale": metadata["is_stale"],
        "stale_reasons": metadata["stale_reasons"],
    }


def get_summary(repo: AssistantDataRepository, params: dict[str, Any]) -> dict[str, Any]:
    b = repo.load_bundle()
    summary = b["summary"]
    vm = b["validation_metrics"]
    bc = vm["baseline_comparison"]
    rs = vm["ranking_stability"]
    ev = [
        {"result_id": "RES-0001", "group_key": "country:egypt", "factor": "top_country_mean_pm25", "value": bc["top_country_mean_pm25"], "contribution": "Rank #1 of 14 countries"},
        {"result_id": "RES-0014", "group_key": "country:australia", "factor": "bottom_country_mean_pm25", "value": bc["bottom_country_mean_pm25"], "contribution": "Rank #14 of 14 countries"},
        {"result_id": "RES-0015", "group_key": "city:new_delhi", "factor": "top_city_mean_pm25", "value": bc["top_city_mean_pm25"], "contribution": "Rank #1 of 20 cities"},
        {"result_id": "RES-0034", "group_key": "city:sydney", "factor": "bottom_city_mean_pm25", "value": bc["bottom_city_mean_pm25"], "contribution": "Rank #20 of 20 cities"},
        {"result_id": None, "group_key": "global_baseline", "factor": "record_weighted_mean_pm25", "value": bc["baseline_global_mean_pm25"], "contribution": f"vs equal-weighted {bc['equal_weighted_14_country_mean_pm25']} (delta +{bc['weighted_vs_equal_country_mean_delta']})"},
        {"result_id": None, "group_key": "validation", "factor": "spearman_mean_vs_median_rank", "value": rs["spearman_mean_vs_median_rank"], "contribution": f"{vm['validated_result_count']} validated results; {vm['validation_result']}"},
    ]
    return {
        "intent": "get_summary",
        "query_function": "get_summary",
        "parameters": params,
        "answer_data": {
            "approved_track": summary["approved_track"],
            "result_count": summary["result_count"],
            "total_records": b["breakdowns"]["baseline"]["total_records"],
            "country_count": len(b["breakdowns"]["country_comparisons"]),
            "city_count": len(b["breakdowns"]["city_comparisons"]),
            "key_findings": summary["key_findings"],
            "baseline_comparison": bc,
            "ranking_stability": rs,
        },
        "evidence": ev,
        "metadata": _base_meta(b["metadata"]),
        "limitation": " ".join(summary["important_limitations"][:2]),
        "unsupported_use_warning": "Not valid for live health advisories, forecasting, or physical mitigation allocation.",
    }


def explain_method(repo: AssistantDataRepository, params: dict[str, Any]) -> dict[str, Any]:
    b = repo.load_bundle()
    vm = b["validation_metrics"]
    bc = vm["baseline_comparison"]
    rs = vm["ranking_stability"]
    bd = b["breakdowns"]
    ev = [
        {"result_id": None, "group_key": "baseline", "factor": "baseline_global_mean_pm25", "value": bc["baseline_global_mean_pm25"], "contribution": "record-weighted mean (ug_m3)"},
        {"result_id": None, "group_key": "baseline", "factor": "equal_weighted_14_country_mean_pm25", "value": bc["equal_weighted_14_country_mean_pm25"], "contribution": f"delta +{bc['weighted_vs_equal_country_mean_delta']} ug_m3"},
        {"result_id": None, "group_key": "baseline", "factor": "baseline_global_median_pm25", "value": bc["baseline_global_median_pm25"], "contribution": "snapshot median (ug_m3)"},
        {"result_id": None, "group_key": "stability", "factor": "spearman_mean_vs_median_rank", "value": rs["spearman_mean_vs_median_rank"], "contribution": f"max rank shift {rs['max_country_rank_shift_mean_vs_median']}"},
        {"result_id": None, "group_key": "stability", "factor": "spearman_mean_vs_trimmed_mean_rank", "value": rs["spearman_mean_vs_trimmed_mean_rank"], "contribution": "10%-trimmed mean check"},
        {"result_id": None, "group_key": "group_size", "factor": "observed_min_country_group_size", "value": vm["observed_min_country_group_size"], "contribution": f"threshold >= {vm['min_group_size_threshold']} ({vm['min_group_size_check']})"},
    ]
    return {
        "intent": "explain_method",
        "query_function": "explain_method",
        "parameters": params,
        "answer_data": {
            "baseline_method": bd["baseline"]["baseline_method"],
            "validation_result": vm["validation_result"],
            "recalculation_mismatches": len(vm["independent_recalculation_mismatches"]),
            "narrative_errors": len(vm["narrative_consistency_errors"]),
            "schema_errors": len(vm["contract_schema_errors"]),
            "baseline_comparison": bc,
            "ranking_stability": rs,
            "min_group_size_threshold": vm["min_group_size_threshold"],
            "observed_min_country_group_size": vm["observed_min_country_group_size"],
            "observed_min_city_group_size": vm["observed_min_city_group_size"],
        },
        "evidence": ev,
        "metadata": _base_meta(b["metadata"]),
        "limitation": STANDARD_LIMITATION,
        "unsupported_use_warning": "Method evaluates comparative snapshot benchmarks only; no predictive modeling is included.",
    }


def explain_limitation(repo: AssistantDataRepository, params: dict[str, Any]) -> dict[str, Any]:
    b = repo.load_bundle()
    lims = b["summary"]["important_limitations"]
    weak_cases = b["breakdowns"]["weak_cases"]
    ev = [
        {
            "result_id": "RES-0040" if wc["case_id"] == "WC-02" else None,
            "group_key": wc["record_or_group"],
            "factor": wc["case_id"],
            "value": wc["concern"],
            "contribution": wc["action_or_limitation"],
        }
        for wc in weak_cases
    ]
    return {
        "intent": "explain_limitation",
        "query_function": "explain_limitation",
        "parameters": params,
        "answer_data": {
            "important_limitations": lims,
            "weak_cases_reviewed_count": len(weak_cases),
            "weak_cases": weak_cases,
            "unsupported_uses": [
                "Real-world regulatory compliance or live public-health advisories",
                "Forecasting, temporal trend inference, or seasonality claims",
                "Physical mitigation allocation or clinical guidance",
                "Co-pollutant (PM10, NO2, O3, SO2, CO) or meteorological modeling",
            ],
        },
        "evidence": ev,
        "metadata": _base_meta(b["metadata"]),
        "limitation": " ".join(lims),
        "unsupported_use_warning": "All limitations apply uniformly across every Track A finding and assistant response.",
    }


def get_data_freshness(repo: AssistantDataRepository, params: dict[str, Any]) -> dict[str, Any]:
    b = repo.load_bundle()
    m = b["metadata"]
    mf = b["manifest"]
    ev = [
        {"result_id": None, "group_key": "version_control", "factor": "data_version", "value": m["data_version"], "contribution": f"expected {m['expected_data_version']}"},
        {"result_id": None, "group_key": "version_control", "factor": "method_version", "value": m["method_version"], "contribution": f"expected {m['expected_method_version']}"},
        {"result_id": None, "group_key": "version_control", "factor": "generated_at", "value": m["generated_at"], "contribution": f"age {m['age_days']} days"},
        {"result_id": None, "group_key": "manifest", "factor": "canonical_record_count", "value": mf["canonical_record_count"], "contribution": f"synthetic={mf['contains_synthetic_data']}, personal_data={mf['contains_personal_data']}"},
    ]
    return {
        "intent": "get_data_freshness",
        "query_function": "get_data_freshness",
        "parameters": params,
        "answer_data": {
            "project_id": m["project_id"],
            "data_version": m["data_version"],
            "method_version": m["method_version"],
            "generated_at": m["generated_at"],
            "snapshot_observed_at": "2026-12-13T00:00:00Z",
            "age_days": m["age_days"],
            "is_stale": m["is_stale"],
            "stale_reasons": m["stale_reasons"],
            "freshness_rule": m["freshness_rule"],
            "canonical_record_count": mf["canonical_record_count"],
            "contains_synthetic_data": mf["contains_synthetic_data"],
            "contains_personal_data": mf["contains_personal_data"],
        },
        "evidence": ev,
        "metadata": _base_meta(m),
        "limitation": STANDARD_LIMITATION,
        "unsupported_use_warning": "Freshness validates snapshot version alignment only; records remain static and synthetic.",
    }

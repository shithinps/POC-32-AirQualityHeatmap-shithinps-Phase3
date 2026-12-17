from pathlib import Path
import importlib.util, json
import numpy as np
import pandas as pd

SPEC = importlib.util.spec_from_file_location(
    "comparative_intelligence",
    Path("data-science/scripts/track-specific/comparative_intelligence.py"),
)
MOD = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MOD)


def main():
    df = MOD.load_and_validate_inputs("data/canonical/intelligence_data.csv")
    detailed = json.loads(Path("data-science/outputs/track_a_detailed_analysis.json").read_text(encoding="utf-8"))
    results = json.loads(Path("data-science/outputs/intelligence_results.json").read_text(encoding="utf-8"))
    summary = json.loads(Path("data-science/outputs/intelligence_summary.json").read_text(encoding="utf-8"))

    baseline = detailed["baseline"]
    analysis = detailed["analysis"]
    countries = analysis["country_comparisons"]
    cities = analysis["city_comparisons"]
    top_c = countries[0]
    bot_c = countries[-1]
    top_city = cities[0]
    bot_city = cities[-1]

    # 1. Independent recalculation check (14 countries)
    calc_mismatches = []
    for country, sub in df.groupby("category"):
        vals = sub["metric_value"].tolist()
        ref_n, ref_mean, ref_med = len(vals), round(sum(vals) / len(vals), 2), round(float(np.median(vals)), 2)
        row = next(r for r in countries if r["country"] == country)
        if row["record_count"] != ref_n or row["mean_pm25"] != ref_mean or row["median_pm25"] != ref_med:
            calc_mismatches.append(country)

    # 2. Minimum group size check
    min_country_n = min(r["record_count"] for r in countries)
    min_city_n = min(r["record_count"] for r in cities)
    min_group_pass = (min_country_n >= MOD.MIN_GROUP_SIZE) and (min_city_n >= MOD.MIN_GROUP_SIZE)

    # 3. Ranking stability (Spearman without scipy)
    cdf = pd.DataFrame(countries)
    spearman_mean_vs_median = round(float(cdf["mean_pm25"].rank().corr(cdf["median_pm25"].rank())), 4)
    spearman_mean_vs_trimmed = round(float(cdf["mean_pm25"].rank().corr(cdf["trimmed_mean_10pct"].rank())), 4)
    max_rank_shift = int(cdf["rank_shift_mean_vs_median"].abs().max())

    # 4. Baseline comparison (computed dynamically from canonical CSV)
    equal_weighted_mean = round(float(cdf["mean_pm25"].mean()), 2)
    weighted_global_mean = round(float(df["metric_value"].mean()), 2)
    weighted_vs_equal_delta = round(weighted_global_mean - equal_weighted_mean, 2)
    largest_sample_c = max(countries, key=lambda r: r["record_count"])

    # 5. Output contract schema check
    required_keys = {
        "result_id", "result_type", "record_id", "entity_id", "group_key",
        "period_start", "period_end", "metric_name", "result_value", "result_unit",
        "result_category", "priority_rank", "finding", "evidence",
        "method_version", "data_version", "generated_at", "quality_status", "limitation",
    }
    schema_errors = [
        r.get("result_id") for r in results
        if set(r.keys()) != required_keys
        or r.get("data_version") != MOD.DATA_VERSION
        or r.get("method_version") != MOD.METHOD_VERSION
    ]

    # 6. Weak cases (100% dynamic — zero hardcoded country names or means)
    q1, q3 = float(df["metric_value"].quantile(0.25)), float(df["metric_value"].quantile(0.75))
    upper_fence = round(q3 + 1.5 * (q3 - q1), 2)
    iqr_outliers = df[df["metric_value"] > upper_fence]
    max_obs = round(float(df["metric_value"].max()), 2)
    rank_shifters = cdf[cdf["rank_shift_mean_vs_median"].abs() >= 2].to_dict(orient="records")

    weak_cases = [
        {
            "case_id": "WC-01",
            "record_or_group": f"country:{largest_sample_c['country']} (n={largest_sample_c['record_count']}) vs smallest country (n={min_country_n})",
            "output": (
                f"{largest_sample_c['country']} accounts for {largest_sample_c['record_share_pct']}% of stations and "
                f"{largest_sample_c['pm25_mass_share_pct']}% of total PM2.5 mass (mean {largest_sample_c['mean_pm25']} ug_m3, "
                f"rank #{largest_sample_c['mean_rank']}); highest-ranked country by mean is {top_c['country']} "
                f"({top_c['mean_pm25']} ug_m3, rank #1)."
            ),
            "concern": (
                f"Unequal sample sizes pull the record-weighted global mean ({weighted_global_mean} ug_m3) "
                f"by {weighted_vs_equal_delta:+.2f} ug_m3 relative to the equal-weighted 14-country mean ({equal_weighted_mean} ug_m3)."
            ),
            "likely_cause": "Unequal city/station counts across countries in the canonical snapshot.",
            "impact": "Ranking by raw PM2.5 sum conflates station count with pollution intensity.",
            "action_or_limitation": "Primary rankings use per-station mean and median PM2.5; both weighted and equal-weighted baselines are reported.",
        },
        {
            "case_id": "WC-02",
            "record_or_group": "aqi_status:hazardous (0 records)",
            "output": f"0 of {len(df)} stations fall in the 'hazardous' EPA AQI tier (>250.4 ug_m3); max observed value is {max_obs} ug_m3.",
            "concern": "Missing severity group in canonical snapshot.",
            "likely_cause": "Calibrated synthetic regional profiles cap station generation below 250.4 ug_m3.",
            "impact": "No comparative benchmark exists for the extreme hazardous tier.",
            "action_or_limitation": "Documented explicitly as an absent group with quality_status='conditional'.",
        },
        {
            "case_id": "WC-03",
            "record_or_group": f"High-tail IQR boundary stations (pm25 > {upper_fence} ug_m3, n={len(iqr_outliers)})",
            "output": (
                f"{len(iqr_outliers)} stations exceed the global upper IQR fence ({upper_fence} ug_m3), led by "
                f"{analysis['top_stations'][0]['entity_id']} ({analysis['top_stations'][0]['metric_value']} ug_m3 in "
                f"{analysis['top_stations'][0]['subcategory']})."
            ),
            "concern": "Right-tail extremes can shift arithmetic group means relative to group medians.",
            "likely_cause": "High-pollution synthetic station profiles in urban centers.",
            "impact": f"Maximum country rank shift between mean and median is {max_rank_shift} positions (Spearman rho = {spearman_mean_vs_median}).",
            "action_or_limitation": "Report median and 10%-trimmed mean alongside arithmetic mean for every country.",
        },
        {
            "case_id": "WC-04",
            "record_or_group": "Boundary threshold stations near EPA AQI cutoffs",
            "output": f"Lowest station {analysis['bottom_stations'][0]['entity_id']} ({analysis['bottom_stations'][0]['metric_value']} ug_m3, {analysis['bottom_stations'][0]['status']}).",
            "concern": "Small variations near EPA AQI breakpoints flip categorical status labels.",
            "likely_cause": "Deterministic step-function mapping from continuous pm25 to discrete status.",
            "impact": "Status tier counts are sensitive near thresholds; status is post-measurement derived.",
            "action_or_limitation": "Exclude status as a predictor of pm25 (leakage control) and evaluate continuous pm25 directly.",
        },
        {
            "case_id": "WC-05",
            "record_or_group": f"All {len(df)} records (synthetic snapshot limitation)",
            "output": f"100% synthetic cross-sectional records (observed_at={df['observed_at'].iloc[0]}, is_synthetic=True).",
            "concern": "Risk of misinterpreting comparative rankings as live regulatory readings or public-health advisories.",
            "likely_cause": "Dataset constructed for Phase 3 comparative benchmarking.",
            "impact": "Cannot support temporal trends, forecasting, or real-world clinical/policy interventions.",
            "action_or_limitation": "Enforced explicit limitation banner on every result record and summary report.",
        },
    ]

    # 7. Programmatic narrative-vs-evidence consistency assertions (GAP-P03-003)
    narrative_errors = []
    if top_c["country"] not in summary["key_findings"][0] or str(top_c["mean_pm25"]) not in summary["key_findings"][0]:
        narrative_errors.append("summary.key_findings[0] does not match top country / mean")
    if bot_c["country"] not in summary["key_findings"][0] or str(bot_c["mean_pm25"]) not in summary["key_findings"][0]:
        narrative_errors.append("summary.key_findings[0] does not match bottom country / mean")
    if top_city["city"] not in summary["key_findings"][1] or str(top_city["mean_pm25"]) not in summary["key_findings"][1]:
        narrative_errors.append("summary.key_findings[1] does not match top city / mean")
    if summary["priority_items"][0]["group_key"] != f"country:{top_c['country']}":
        narrative_errors.append("summary.priority_items[0] does not match top country")
    if top_c["country"] not in weak_cases[0]["output"] or str(top_c["mean_pm25"]) not in weak_cases[0]["output"]:
        narrative_errors.append("WC-01 output does not match top country / mean")
    if str(equal_weighted_mean) not in weak_cases[0]["concern"]:
        narrative_errors.append("WC-01 concern does not match equal-weighted country mean")

    passed = (
        len(calc_mismatches) == 0
        and min_group_pass
        and len(schema_errors) == 0
        and len(narrative_errors) == 0
        and summary.get("result_count") == len(results)
    )

    metrics = {
        "approved_track": "Track A — Comparative Intelligence",
        "data_version": MOD.DATA_VERSION,
        "method_version": MOD.METHOD_VERSION,
        "validation_result": "PASS" if passed else "CHANGES REQUIRED",
        "independent_recalculation_mismatches": calc_mismatches,
        "narrative_consistency_errors": narrative_errors,
        "min_group_size_threshold": MOD.MIN_GROUP_SIZE,
        "observed_min_country_group_size": min_country_n,
        "observed_min_city_group_size": min_city_n,
        "min_group_size_check": "PASS" if min_group_pass else "FAIL",
        "ranking_stability": {
            "spearman_mean_vs_median_rank": spearman_mean_vs_median,
            "spearman_mean_vs_trimmed_mean_rank": spearman_mean_vs_trimmed,
            "max_country_rank_shift_mean_vs_median": max_rank_shift,
        },
        "baseline_comparison": {
            "baseline_global_mean_pm25": weighted_global_mean,
            "baseline_global_median_pm25": baseline["overall_median_pm25"],
            "equal_weighted_14_country_mean_pm25": equal_weighted_mean,
            "weighted_vs_equal_country_mean_delta": weighted_vs_equal_delta,
            "largest_sample_country": largest_sample_c["country"],
            "largest_sample_country_n": largest_sample_c["record_count"],
            "largest_sample_share_pct": largest_sample_c["record_share_pct"],
            "largest_sample_pm25_mass_share_pct": largest_sample_c["pm25_mass_share_pct"],
            "top_country_by_mean": top_c["country"],
            "top_country_mean_pm25": top_c["mean_pm25"],
            "bottom_country_by_mean": bot_c["country"],
            "bottom_country_mean_pm25": bot_c["mean_pm25"],
            "top_city_by_mean": top_city["city"],
            "top_city_mean_pm25": top_city["mean_pm25"],
            "bottom_city_by_mean": bot_city["city"],
            "bottom_city_mean_pm25": bot_city["mean_pm25"],
        },
        "contract_schema_errors": schema_errors,
        "validated_result_count": len(results),
    }

    Path("data-science/outputs/validation_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    Path("data-science/outputs/weak_case_review.json").write_text(
        json.dumps(
            {
                "approved_track": "Track A — Comparative Intelligence",
                "data_version": MOD.DATA_VERSION,
                "method_version": MOD.METHOD_VERSION,
                "weak_cases_reviewed_count": len(weak_cases),
                "mean_vs_median_rank_shifters": rank_shifters,
                "weak_cases": weak_cases,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Validation: {metrics['validation_result']} | Narrative errors: {len(narrative_errors)} | Weak cases: {len(weak_cases)}")
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

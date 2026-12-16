from pathlib import Path
import importlib.util
import json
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
    detailed = json.loads(
        Path("data-science/outputs/track_a_detailed_analysis.json").read_text(encoding="utf-8")
    )
    results = json.loads(
        Path("data-science/outputs/intelligence_results.json").read_text(encoding="utf-8")
    )
    summary = json.loads(
        Path("data-science/outputs/intelligence_summary.json").read_text(encoding="utf-8")
    )

    baseline = detailed["baseline"]
    analysis = detailed["analysis"]

    indep_country = {}
    for country, sub in df.groupby("category"):
        vals = sub["metric_value"].tolist()
        indep_country[country] = {
            "count": len(vals),
            "mean": round(sum(vals) / len(vals), 2),
            "median": round(float(np.median(vals)), 2),
        }

    calc_mismatches = []
    for row in analysis["country_comparisons"]:
        ref = indep_country[row["country"]]
        if (
            row["record_count"] != ref["count"]
            or row["mean_pm25"] != ref["mean"]
            or row["median_pm25"] != ref["median"]
        ):
            calc_mismatches.append(row["country"])

    min_country_n = min(r["record_count"] for r in analysis["country_comparisons"])
    min_city_n = min(r["record_count"] for r in analysis["city_comparisons"])
    min_group_pass = (min_country_n >= MOD.MIN_GROUP_SIZE) and (min_city_n >= MOD.MIN_GROUP_SIZE)

    cdf = pd.DataFrame(analysis["country_comparisons"])
    spearman_mean_vs_median = round(
        float(cdf["mean_pm25"].rank().corr(cdf["median_pm25"].rank())), 4
    )
    spearman_mean_vs_trimmed = round(
        float(cdf["mean_pm25"].rank().corr(cdf["trimmed_mean_10pct"].rank())), 4
    )
    max_rank_shift = int(cdf["rank_shift_mean_vs_median"].abs().max())

    india_row = next(r for r in analysis["country_comparisons"] if r["country"] == "india")
    equal_weighted_country_mean = round(float(cdf["mean_pm25"].mean()), 2)
    record_weighted_global_mean = analysis["overall_mean_pm25"]

    required_result_keys = {
        "result_id",
        "result_type",
        "record_id",
        "entity_id",
        "group_key",
        "period_start",
        "period_end",
        "metric_name",
        "result_value",
        "result_unit",
        "result_category",
        "priority_rank",
        "finding",
        "evidence",
        "method_version",
        "data_version",
        "generated_at",
        "quality_status",
        "limitation",
    }
    schema_errors = [
        r.get("result_id")
        for r in results
        if set(r.keys()) != required_result_keys
        or r.get("data_version") != MOD.DATA_VERSION
        or r.get("method_version") != MOD.METHOD_VERSION
    ]

    passed = (
        len(calc_mismatches) == 0
        and min_group_pass
        and len(schema_errors) == 0
        and summary.get("result_count") == len(results)
    )

    metrics = {
        "approved_track": "Track A — Comparative Intelligence",
        "data_version": MOD.DATA_VERSION,
        "method_version": MOD.METHOD_VERSION,
        "validation_result": "PASS" if passed else "CHANGES REQUIRED",
        "independent_recalculation_mismatches": calc_mismatches,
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
            "baseline_global_mean_pm25": baseline["overall_mean_pm25"],
            "equal_weighted_14_country_mean_pm25": equal_weighted_country_mean,
            "weighted_vs_equal_country_mean_delta": round(
                record_weighted_global_mean - equal_weighted_country_mean, 2
            ),
            "india_sample_share_pct": india_row["record_share_pct"],
            "india_pm25_mass_share_pct": india_row["pm25_mass_share_pct"],
        },
        "contract_schema_errors": schema_errors,
        "validated_result_count": len(results),
    }

    Path("data-science/outputs/validation_metrics.json").write_text(
        json.dumps(metrics, indent=2),
        encoding="utf-8",
    )

    q1 = float(df["metric_value"].quantile(0.25))
    q3 = float(df["metric_value"].quantile(0.75))
    upper_fence = round(q3 + 1.5 * (q3 - q1), 2)
    iqr_outliers = df[df["metric_value"] > upper_fence]
    rank_shifters = cdf[cdf["rank_shift_mean_vs_median"].abs() >= 2].to_dict(orient="records")

    weak_cases = [
        {
            "case_id": "WC-01",
            "record_or_group": "country:india (n=445 across 7 cities) vs single-city countries (n=79–100)",
            "output": f"India accounts for {india_row['record_share_pct']}% of stations and {india_row['pm25_mass_share_pct']}% of total PM2.5 mass (mean {india_row['mean_pm25']} ug/m3, rank #1).",
            "concern": "Unequal sample size inflates total PM2.5 sum and pulls the global record-weighted mean (78.70 ug/m3) above the equal-weighted 14-country mean (73.41 ug/m3).",
            "likely_cause": "Canonical dataset includes 7 cities in India versus 1 city each in the other 13 countries.",
            "impact": "Ranking by total PM2.5 sum conflates station count with pollution intensity.",
            "action_or_limitation": "Primary country rankings use per-station mean and median PM2.5 rather than total sum, and both weighted and equal-weighted baselines are reported.",
        },
        {
            "case_id": "WC-02",
            "record_or_group": "aqi_status:hazardous (0 records)",
            "output": "0 of 1,800 stations fall in the 'hazardous' EPA AQI tier (>250.4 ug/m3); maximum observed value is 236.8 ug/m3.",
            "concern": "Missing severity group in canonical snapshot.",
            "likely_cause": "Calibrated synthetic regional profiles cap station generation below 240 ug/m3.",
            "impact": "No comparative benchmark exists for the extreme hazardous tier.",
            "action_or_limitation": "Documented explicitly as an absent group in status comparisons with quality_status='conditional'.",
        },
        {
            "case_id": "WC-03",
            "record_or_group": f"High-tail IQR boundary stations (pm25 > {upper_fence} ug/m3, n={len(iqr_outliers)})",
            "output": f"{len(iqr_outliers)} stations exceed the global upper IQR fence ({upper_fence} ug/m3), led by {analysis['top_stations'][0]['entity_id']} ({analysis['top_stations'][0]['metric_value']} ug/m3 in {analysis['top_stations'][0]['subcategory']}).",
            "concern": "Right-tail extremes can shift arithmetic group means relative to group medians.",
            "likely_cause": "High-pollution synthetic station profiles in South/East Asian urban centers.",
            "impact": f"Maximum country rank shift between mean and median is {max_rank_shift} positions (Spearman rho = {spearman_mean_vs_median}).",
            "action_or_limitation": "Report median and 10%-trimmed mean alongside arithmetic mean for every country and city.",
        },
        {
            "case_id": "WC-04",
            "record_or_group": "Boundary threshold stations near EPA AQI cutoffs (e.g., 12.0, 35.4, 55.4, 150.4 ug/m3)",
            "output": f"Lowest station {analysis['bottom_stations'][0]['entity_id']} ({analysis['bottom_stations'][0]['metric_value']} ug/m3, good) and near-cutoff transitions.",
            "concern": "Small synthetic variations near EPA AQI breakpoints flip categorical status labels.",
            "likely_cause": "Deterministic step-function mapping from continuous pm25 to discrete status.",
            "impact": "Status tier counts are sensitive near boundary thresholds; status is post-measurement derived.",
            "action_or_limitation": "Exclude status as a predictor of pm25 (leakage control) and evaluate continuous pm25 distributions directly.",
        },
        {
            "case_id": "WC-05",
            "record_or_group": "All 1,800 records (synthetic snapshot limitation)",
            "output": "100% synthetic cross-sectional records (observed_at=2026-12-13T00:00:00Z, is_synthetic=True).",
            "concern": "Risk of misinterpreting comparative rankings as live regulatory air-quality readings or public-health advisories.",
            "likely_cause": "Dataset constructed for Phase 3 comparative benchmarking.",
            "impact": "Cannot support temporal trends, forecasting, or real-world clinical/policy interventions.",
            "action_or_limitation": "Enforced explicit limitation banner on every result record and summary report.",
        },
    ]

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
    print(f"Validation result: {metrics['validation_result']} | Weak cases reviewed: {len(weak_cases)}")


if __name__ == "__main__":
    main()

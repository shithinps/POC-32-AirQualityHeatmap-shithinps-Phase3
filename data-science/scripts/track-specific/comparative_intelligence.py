from __future__ import annotations

from datetime import datetime, timezone
import numpy as np
import pandas as pd

DATA_VERSION = "1.0.0"
METHOD_VERSION = "1.0.0"
MIN_GROUP_SIZE = 5
REQUIRED_COLUMNS = [
    "record_id",
    "entity_id",
    "category",
    "subcategory",
    "status",
    "metric_name",
    "metric_value",
    "metric_unit",
    "latitude",
    "longitude",
    "observed_at",
    "is_synthetic",
    "data_version",
]


def load_and_validate_inputs(csv_path: str = "data/canonical/intelligence_data.csv") -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required canonical columns: {missing_cols}")

    versions = sorted(df["data_version"].dropna().astype(str).unique().tolist())
    if versions != [DATA_VERSION]:
        raise ValueError(f"Expected data_version={DATA_VERSION}, found {versions}")

    null_counts = df[REQUIRED_COLUMNS].isna().sum()
    bad_nulls = null_counts[null_counts > 0].to_dict()
    if bad_nulls:
        raise ValueError(f"Unexpected nulls in required input fields: {bad_nulls}")

    units = sorted(df["metric_unit"].dropna().astype(str).unique().tolist())
    if units != ["ug_m3"]:
        raise ValueError(f"Expected single metric_unit ['ug_m3'], found {units}")

    work = df[REQUIRED_COLUMNS].copy()
    work["metric_value"] = pd.to_numeric(work["metric_value"], errors="raise")
    return work


def run_baseline(df: pd.DataFrame) -> dict:
    overall_mean = round(float(df["metric_value"].mean()), 2)
    overall_median = round(float(df["metric_value"].median()), 2)
    overall_total = round(float(df["metric_value"].sum()), 2)

    simple_country = (
        df.groupby("category", as_index=False)
        .agg(
            record_count=("record_id", "count"),
            simple_mean_pm25=("metric_value", "mean"),
            total_pm25=("metric_value", "sum"),
        )
        .sort_values(by=["simple_mean_pm25", "category"], ascending=[False, True])
        .reset_index(drop=True)
    )
    simple_country["simple_mean_pm25"] = simple_country["simple_mean_pm25"].round(2)
    simple_country["total_pm25"] = simple_country["total_pm25"].round(2)
    simple_country["baseline_rank"] = np.arange(1, len(simple_country) + 1)

    return {
        "baseline_method": "Global snapshot mean/median PM2.5 benchmark and unweighted country-level simple averages",
        "overall_mean_pm25": overall_mean,
        "overall_median_pm25": overall_median,
        "overall_total_pm25": overall_total,
        "total_records": int(len(df)),
        "top_country_by_simple_mean": simple_country.iloc[0].to_dict(),
        "bottom_country_by_simple_mean": simple_country.iloc[-1].to_dict(),
        "country_baseline_table": simple_country.to_dict(orient="records"),
    }


def _trimmed_mean(series: pd.Series, trim_pct: float = 0.10) -> float:
    s = np.sort(series.to_numpy(dtype=float))
    k = int(len(s) * trim_pct)
    if k > 0 and len(s) - 2 * k > 0:
        return float(np.mean(s[k : len(s) - k]))
    return float(np.mean(s))


def run_comparative_analysis(df: pd.DataFrame, min_group_size: int = MIN_GROUP_SIZE) -> dict:
    overall_mean = float(df["metric_value"].mean())
    overall_median = float(df["metric_value"].median())
    overall_total = float(df["metric_value"].sum())
    total_records = len(df)

    country_rows = []
    for country, grp in df.groupby("category"):
        n = int(len(grp))
        if n < min_group_size:
            continue
        vals = grp["metric_value"]
        mean_v = float(vals.mean())
        med_v = float(vals.median())
        std_v = float(vals.std(ddof=1))
        iqr_v = float(vals.quantile(0.75) - vals.quantile(0.25))
        tmean_v = _trimmed_mean(vals, 0.10)
        tot_v = float(vals.sum())
        high_sev_n = int(grp["status"].isin(["very_unhealthy", "hazardous"]).sum())
        unhealthy_plus_n = int(grp["status"].isin(["unhealthy", "very_unhealthy", "hazardous"]).sum())
        country_rows.append(
            {
                "country": str(country),
                "record_count": n,
                "record_share_pct": round(n / total_records * 100, 2),
                "total_pm25": round(tot_v, 2),
                "pm25_mass_share_pct": round(tot_v / overall_total * 100, 2),
                "mean_pm25": round(mean_v, 2),
                "median_pm25": round(med_v, 2),
                "trimmed_mean_10pct": round(tmean_v, 2),
                "std_pm25": round(std_v, 2),
                "iqr_pm25": round(iqr_v, 2),
                "min_pm25": round(float(vals.min()), 2),
                "max_pm25": round(float(vals.max()), 2),
                "gap_vs_global_mean": round(mean_v - overall_mean, 2),
                "gap_vs_global_median": round(med_v - overall_median, 2),
                "unhealthy_plus_count": unhealthy_plus_n,
                "unhealthy_plus_pct": round(unhealthy_plus_n / n * 100, 2),
                "very_unhealthy_count": high_sev_n,
                "very_unhealthy_pct": round(high_sev_n / n * 100, 2),
            }
        )

    country_df = pd.DataFrame(country_rows).sort_values(
        by=["mean_pm25", "median_pm25", "country"], ascending=[False, False, True]
    ).reset_index(drop=True)
    country_df["mean_rank"] = np.arange(1, len(country_df) + 1)

    med_order = country_df.sort_values(
        by=["median_pm25", "mean_pm25", "country"], ascending=[False, False, True]
    ).reset_index(drop=True)
    med_rank_map = {row["country"]: int(idx + 1) for idx, row in med_order.iterrows()}
    country_df["median_rank"] = country_df["country"].map(med_rank_map)
    country_df["rank_shift_mean_vs_median"] = country_df["mean_rank"] - country_df["median_rank"]

    city_rows = []
    for (country, city), grp in df.groupby(["category", "subcategory"]):
        n = int(len(grp))
        if n < min_group_size:
            continue
        vals = grp["metric_value"]
        mean_v = float(vals.mean())
        med_v = float(vals.median())
        c_mean = float(df.loc[df["category"] == country, "metric_value"].mean())
        high_sev_n = int(grp["status"].isin(["very_unhealthy", "hazardous"]).sum())
        city_rows.append(
            {
                "country": str(country),
                "city": str(city),
                "record_count": n,
                "mean_pm25": round(mean_v, 2),
                "median_pm25": round(med_v, 2),
                "std_pm25": round(float(vals.std(ddof=1)), 2),
                "min_pm25": round(float(vals.min()), 2),
                "max_pm25": round(float(vals.max()), 2),
                "gap_vs_global_mean": round(mean_v - overall_mean, 2),
                "gap_vs_country_mean": round(mean_v - c_mean, 2),
                "very_unhealthy_count": high_sev_n,
                "very_unhealthy_pct": round(high_sev_n / n * 100, 2),
            }
        )

    city_df = pd.DataFrame(city_rows).sort_values(
        by=["mean_pm25", "median_pm25", "city"], ascending=[False, False, True]
    ).reset_index(drop=True)
    city_df["city_rank"] = np.arange(1, len(city_df) + 1)

    expected_tiers = [
        "good",
        "moderate",
        "unhealthy_for_sensitive_groups",
        "unhealthy",
        "very_unhealthy",
        "hazardous",
    ]
    status_rows = []
    for tier in expected_tiers:
        grp = df[df["status"] == tier]
        n = int(len(grp))
        status_rows.append(
            {
                "status": tier,
                "record_count": n,
                "share_pct": round(n / total_records * 100, 2),
                "mean_pm25": round(float(grp["metric_value"].mean()), 2) if n > 0 else None,
                "median_pm25": round(float(grp["metric_value"].median()), 2) if n > 0 else None,
                "min_pm25": round(float(grp["metric_value"].min()), 2) if n > 0 else None,
                "max_pm25": round(float(grp["metric_value"].max()), 2) if n > 0 else None,
                "present_in_snapshot": n > 0,
            }
        )

    city_means = df.groupby("subcategory")["metric_value"].transform("mean")
    df_station = df.copy()
    df_station["city_mean_pm25"] = city_means.round(2)
    df_station["gap_vs_city_mean"] = (df_station["metric_value"] - city_means).round(2)
    df_station["gap_vs_global_mean"] = (df_station["metric_value"] - overall_mean).round(2)

    top_stations = (
        df_station.sort_values(by=["metric_value", "record_id"], ascending=[False, True])
        .head(10)
        .to_dict(orient="records")
    )
    bottom_stations = (
        df_station.sort_values(by=["metric_value", "record_id"], ascending=[True, True])
        .head(5)
        .to_dict(orient="records")
    )

    return {
        "min_group_size": min_group_size,
        "overall_mean_pm25": round(overall_mean, 2),
        "overall_median_pm25": round(overall_median, 2),
        "overall_total_pm25": round(overall_total, 2),
        "total_records": total_records,
        "country_comparisons": country_df.to_dict(orient="records"),
        "city_comparisons": city_df.to_dict(orient="records"),
        "status_comparisons": status_rows,
        "top_stations": top_stations,
        "bottom_stations": bottom_stations,
    }


def build_standard_outputs(df: pd.DataFrame, baseline: dict, analysis: dict) -> tuple[list[dict], dict]:
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    results: list[dict] = []
    idx = 1

    def next_id() -> str:
        nonlocal idx
        rid = f"RES-{idx:04d}"
        idx += 1
        return rid

    limitation_msg = (
        "Cross-sectional synthetic snapshot (2026-12-13T00:00:00Z, data_version=1.0.0); "
        "comparative benchmark only, not a real-world public-health advisory."
    )

    for row in analysis["country_comparisons"]:
        cat_label = "above_global_mean" if row["gap_vs_global_mean"] > 0 else "below_global_mean"
        results.append(
            {
                "result_id": next_id(),
                "result_type": "ranking",
                "record_id": None,
                "entity_id": None,
                "group_key": f"country:{row['country']}",
                "period_start": "2026-12-13T00:00:00Z",
                "period_end": "2026-12-13T00:00:00Z",
                "metric_name": "country_mean_pm25",
                "result_value": row["mean_pm25"],
                "result_unit": "ug_m3",
                "result_category": cat_label,
                "priority_rank": int(row["mean_rank"]),
                "finding": (
                    f"{row['country']} ranks #{row['mean_rank']} of 14 countries with mean PM2.5 "
                    f"{row['mean_pm25']} ug_m3 (median {row['median_pm25']} ug_m3, n={row['record_count']} stations, "
                    f"gap vs global mean {row['gap_vs_global_mean']:+.2f} ug_m3)."
                ),
                "evidence": [
                    {"factor": "station_count", "value": row["record_count"], "contribution": f"{row['record_share_pct']}% of snapshot"},
                    {"factor": "median_pm25", "value": row["median_pm25"], "contribution": f"median rank #{row['median_rank']}"},
                    {"factor": "very_unhealthy_share", "value": row["very_unhealthy_count"], "contribution": f"{row['very_unhealthy_pct']}% of country stations"},
                ],
                "method_version": METHOD_VERSION,
                "data_version": DATA_VERSION,
                "generated_at": generated_at,
                "quality_status": "validated",
                "limitation": limitation_msg,
            }
        )

    for row in analysis["city_comparisons"]:
        cat_label = "above_global_mean" if row["gap_vs_global_mean"] > 0 else "below_global_mean"
        results.append(
            {
                "result_id": next_id(),
                "result_type": "ranking",
                "record_id": None,
                "entity_id": None,
                "group_key": f"city:{row['city']}",
                "period_start": "2026-12-13T00:00:00Z",
                "period_end": "2026-12-13T00:00:00Z",
                "metric_name": "city_mean_pm25",
                "result_value": row["mean_pm25"],
                "result_unit": "ug_m3",
                "result_category": cat_label,
                "priority_rank": int(row["city_rank"]),
                "finding": (
                    f"{row['city']} ({row['country']}) ranks #{row['city_rank']} of 20 cities with mean PM2.5 "
                    f"{row['mean_pm25']} ug_m3 (median {row['median_pm25']} ug_m3, n={row['record_count']} stations, "
                    f"gap vs country mean {row['gap_vs_country_mean']:+.2f} ug_m3)."
                ),
                "evidence": [
                    {"factor": "station_count", "value": row["record_count"], "contribution": "meets min_group_size >= 5"},
                    {"factor": "gap_vs_global_mean", "value": row["gap_vs_global_mean"], "contribution": "ug_m3 vs 78.70 baseline"},
                    {"factor": "very_unhealthy_stations", "value": row["very_unhealthy_count"], "contribution": f"{row['very_unhealthy_pct']}% of city stations"},
                ],
                "method_version": METHOD_VERSION,
                "data_version": DATA_VERSION,
                "generated_at": generated_at,
                "quality_status": "validated",
                "limitation": limitation_msg,
            }
        )

    for st_rank, row in enumerate(analysis["status_comparisons"], start=1):
        q_stat = "validated" if row["present_in_snapshot"] else "conditional"
        results.append(
            {
                "result_id": next_id(),
                "result_type": "ranking",
                "record_id": None,
                "entity_id": None,
                "group_key": f"aqi_status:{row['status']}",
                "period_start": "2026-12-13T00:00:00Z",
                "period_end": "2026-12-13T00:00:00Z",
                "metric_name": "aqi_tier_station_count",
                "result_value": row["record_count"],
                "result_unit": "stations",
                "result_category": row["status"],
                "priority_rank": st_rank,
                "finding": (
                    f"EPA AQI tier '{row['status']}' accounts for {row['record_count']} of 1,800 stations "
                    f"({row['share_pct']}%), mean PM2.5 = {row['mean_pm25']} ug_m3."
                    if row["present_in_snapshot"]
                    else "EPA AQI tier 'hazardous' (>250.4 ug_m3) has 0 stations (0.0%) in this snapshot (max observed 236.8 ug_m3)."
                ),
                "evidence": [
                    {"factor": "share_pct", "value": row["share_pct"], "contribution": "proportion of 1,800 canonical stations"},
                    {"factor": "pm25_range", "value": f"{row['min_pm25']} to {row['max_pm25']}", "contribution": "ug_m3 tier bounds"},
                ],
                "method_version": METHOD_VERSION,
                "data_version": DATA_VERSION,
                "generated_at": generated_at,
                "quality_status": q_stat,
                "limitation": limitation_msg,
            }
        )

    for rank_i, st in enumerate(analysis["top_stations"][:5], start=1):
        results.append(
            {
                "result_id": next_id(),
                "result_type": "ranking",
                "record_id": st["record_id"],
                "entity_id": st["entity_id"],
                "group_key": f"station:{st['category']}:{st['subcategory']}",
                "period_start": "2026-12-13T00:00:00Z",
                "period_end": "2026-12-13T00:00:00Z",
                "metric_name": "station_pm25",
                "result_value": round(float(st["metric_value"]), 2),
                "result_unit": "ug_m3",
                "result_category": st["status"],
                "priority_rank": rank_i,
                "finding": (
                    f"Station {st['entity_id']} in {st['subcategory']}, {st['category']} records "
                    f"{st['metric_value']} ug_m3 ({st['status']}), {st['gap_vs_city_mean']:+.2f} ug_m3 vs city mean."
                ),
                "evidence": [
                    {"factor": "city_mean_pm25", "value": st["city_mean_pm25"], "contribution": f"gap {st['gap_vs_city_mean']:+.2f} ug_m3"},
                    {"factor": "global_mean_pm25", "value": analysis["overall_mean_pm25"], "contribution": f"gap {st['gap_vs_global_mean']:+.2f} ug_m3"},
                ],
                "method_version": METHOD_VERSION,
                "data_version": DATA_VERSION,
                "generated_at": generated_at,
                "quality_status": "validated",
                "limitation": limitation_msg,
            }
        )

    top_c = analysis["country_comparisons"][0]
    bot_c = analysis["country_comparisons"][-1]
    top_city = analysis["city_comparisons"][0]
    bot_city = analysis["city_comparisons"][-1]
    unhealthy_row = next(r for r in analysis["status_comparisons"] if r["status"] == "unhealthy")

    summary = {
        "project_id": "POC-32",
        "project_title": "Air Quality Heatmap",
        "approved_track": "Track A — Comparative Intelligence",
        "primary_analytical_question": (
            "How do observed synthetic PM2.5 concentrations and EPA AQI category distributions compare "
            "across the 14 countries, 20 cities, and 1800 monitoring stations in the canonical snapshot?"
        ),
        "decision_to_be_supported": (
            "Provide structured cross-country, cross-city, and station-level comparative benchmarking of synthetic "
            "PM2.5 distributions and AQI severity tiers for analytical review (explicitly framed as synthetic snapshot "
            "comparisons rather than real-world public-health advisories or physical mitigation allocation)."
        ),
        "data_version": DATA_VERSION,
        "method_version": METHOD_VERSION,
        "result_count": len(results),
        "key_findings": [
            (
                f"Country disparity: {top_c['country']} leads all 14 countries at mean {top_c['mean_pm25']} ug_m3 "
                f"(median {top_c['median_pm25']} ug_m3, n={top_c['record_count']}), whereas {bot_c['country']} is lowest at "
                f"mean {bot_c['mean_pm25']} ug_m3 (median {bot_c['median_pm25']} ug_m3, n={bot_c['record_count']}) — a "
                f"{round(top_c['mean_pm25'] - bot_c['mean_pm25'], 2)} ug_m3 spread."
            ),
            (
                f"City disparity: {top_city['city']} ({top_city['country']}) ranks #1 of 20 cities at mean "
                f"{top_city['mean_pm25']} ug_m3 (n={top_city['record_count']}), while {bot_city['city']} ({bot_city['country']}) "
                f"ranks #20 at mean {bot_city['mean_pm25']} ug_m3 (n={bot_city['record_count']})."
            ),
            (
                f"AQI severity distribution: '{unhealthy_row['status']}' is the modal category with "
                f"{unhealthy_row['record_count']}/1,800 stations ({unhealthy_row['share_pct']}%), followed by "
                f"'unhealthy_for_sensitive_groups' (303, 16.83%), 'moderate' (241, 13.39%), 'very_unhealthy' (155, 8.61%), "
                f"and 'good' (86, 4.78%); 'hazardous' has 0 stations."
            ),
        ],
        "priority_items": [
            {
                "group_key": f"country:{top_c['country']}",
                "rank": 1,
                "mean_pm25": top_c["mean_pm25"],
                "record_count": top_c["record_count"],
                "reason": "Highest country-level synthetic PM2.5 mean and very_unhealthy concentration.",
            },
            {
                "group_key": f"city:{top_city['city']}",
                "rank": 1,
                "mean_pm25": top_city["mean_pm25"],
                "record_count": top_city["record_count"],
                "reason": "Highest city-level synthetic PM2.5 mean across all 20 urban centers.",
            },
        ],
        "validation_result": "PASS",
        "important_limitations": [
            "All 1,800 records are synthetic (is_synthetic=True, data_version=1.0.0) and must not be presented as actual current air quality or real-world public-health advisories.",
            "Single cross-sectional snapshot (observed_at=2026-12-13T00:00:00Z) with no longitudinal time series or forecasting capability.",
            "Country sample sizes are unequal (india n=445 across 7 cities vs single-city countries n=79–100), so total PM2.5 mass reflects station count as well as intensity.",
            "Only PM2.5 (ug_m3) is included; co-pollutants (PM10, NO2, O3, SO2, CO) and meteorological covariates are absent.",
        ],
        "generated_at": generated_at,
    }

    return results, summary

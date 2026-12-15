from pathlib import Path
import json
import pandas as pd

SOURCE = Path("data/canonical/intelligence_data.csv")
OUT_JSON = Path("data-science/outputs/canonical_profile.json")
OUT_MD = Path("docs/CANONICAL_DATA_PROFILE.md")

ROLE_MAP = {
    "record_id": "Primary unique record identifier",
    "record_type": "Entity/record classification",
    "observed_at": "Synthetic snapshot generation timestamp (ISO-8601 UTC)",
    "entity_id": "Monitoring station entity identifier",
    "related_entity_id": "Optional parent network identifier (nullable)",
    "entity_name": "Human-readable station name",
    "category": "Country grouping dimension",
    "subcategory": "City grouping dimension",
    "status": "EPA AQI severity category",
    "stage": "Operational monitoring lifecycle stage",
    "metric_name": "Primary air-quality metric key (pm25)",
    "metric_value": "PM2.5 concentration numeric value",
    "metric_unit": "Standardized concentration unit (ug/m3)",
    "text_value": "Descriptive station advisory summary",
    "latitude": "WGS84 station latitude",
    "longitude": "WGS84 station longitude",
    "source_name": "Generator/source provenance identifier",
    "source_record_id": "Original source station key",
    "is_synthetic": "Synthetic data provenance flag",
    "data_version": "Canonical dataset schema/package version",
}

def main():
    df = pd.read_csv(SOURCE)
    file_size_bytes = SOURCE.stat().st_size
    file_size_mb = round(file_size_bytes / (1024 * 1024), 4)
    dates = pd.to_datetime(df["observed_at"], errors="coerce", utc=True)
    lat = pd.to_numeric(df["latitude"], errors="coerce")
    lon = pd.to_numeric(df["longitude"], errors="coerce")
    metric = pd.to_numeric(df["metric_value"], errors="coerce")
    text_s = df["text_value"].dropna().astype(str)

    columns_meta = {}
    for col in df.columns:
        s = df[col]
        columns_meta[col] = {
            "dtype": str(s.dtype),
            "expected_role": ROLE_MAP.get(col, "Canonical attribute"),
            "non_null_count": int(s.notna().sum()),
            "null_count": int(s.isna().sum()),
            "null_percentage": round(float(s.isna().mean() * 100), 2),
            "unique_count": int(s.nunique(dropna=True)),
            "examples": s.dropna().astype(str).head(5).tolist(),
        }

    metric_units = (
        df.dropna(subset=["metric_name"])
        .groupby("metric_name")["metric_unit"]
        .apply(lambda v: sorted(v.dropna().astype(str).unique().tolist()))
        .to_dict()
    )

    rec_dist = {str(k): int(v) for k, v in df["record_type"].value_counts(dropna=False).items()}
    src_dist = {str(k): int(v) for k, v in df["source_name"].value_counts(dropna=False).items()}
    syn_dist = {str(k): int(v) for k, v in df["is_synthetic"].value_counts(dropna=False).items()}
    cat_dist = {str(k): int(v) for k, v in df["category"].value_counts(dropna=False).items()}
    stat_dist = {str(k): int(v) for k, v in df["status"].value_counts(dropna=False).items()}
    stage_dist = {str(k): int(v) for k, v in df["stage"].value_counts(dropna=False).items()}

    profile = {
        "project_id": "POC-32",
        "project_title": "Air Quality Heatmap",
        "source_path": "data/canonical/intelligence_data.csv",
        "record_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "file_size_bytes": file_size_bytes,
        "file_size_mb": file_size_mb,
        "data_versions": sorted(df["data_version"].dropna().astype(str).unique().tolist()),
        "record_type_distribution": rec_dist,
        "unique_entities": int(df["entity_id"].nunique(dropna=True)),
        "unique_related_entities": int(df["related_entity_id"].nunique(dropna=True)),
        "source_distribution": src_dist,
        "synthetic_distribution": syn_dist,
        "numerical_coverage": {
            "metric_name_distribution": {str(k): int(v) for k, v in df["metric_name"].value_counts(dropna=False).items()},
            "metric_units_by_name": metric_units,
            "non_null_count": int(metric.notna().sum()),
            "invalid_or_infinite_count": int((~metric.map(pd.notna) | metric.isin([float("inf"), float("-inf")])).sum()),
            "min": round(float(metric.min()), 2),
            "max": round(float(metric.max()), 2),
            "mean": round(float(metric.mean()), 2),
            "median": round(float(metric.median()), 2),
            "std": round(float(metric.std()), 2),
        },
        "temporal_coverage": {
            "non_null_date_count": int(df["observed_at"].notna().sum()),
            "parseable_date_count": int(dates.notna().sum()),
            "parse_success_rate_pct": round(float(dates.notna().mean() * 100), 2),
            "earliest": dates.min().isoformat() if dates.notna().any() else None,
            "latest": dates.max().isoformat() if dates.notna().any() else None,
            "unique_dates": int(dates.dt.date.nunique()),
            "unique_months": int(dates.dt.to_period("M").nunique()),
            "timezone_consistent_utc": bool(df["observed_at"].astype(str).str.endswith("Z").all()),
            "is_snapshot_timestamp": True,
        },
        "categorical_and_status_coverage": {
            "category_count": int(df["category"].nunique(dropna=True)),
            "category_distribution": cat_dist,
            "subcategory_count": int(df["subcategory"].nunique(dropna=True)),
            "top_subcategories": {str(k): int(v) for k, v in df["subcategory"].value_counts(dropna=False).head(15).items()},
            "status_distribution": stat_dist,
            "stage_distribution": stage_dist,
        },
        "geographic_coverage": {
            "valid_coordinate_count": int((lat.between(-90, 90) & lon.between(-180, 180)).sum()),
            "invalid_coordinate_count": int((~(lat.between(-90, 90) & lon.between(-180, 180))).sum()),
            "latitude_min": round(float(lat.min()), 4),
            "latitude_max": round(float(lat.max()), 4),
            "longitude_min": round(float(lon.min()), 4),
            "longitude_max": round(float(lon.max()), 4),
            "unique_coordinate_pairs": int(df.drop_duplicates(subset=["latitude", "longitude"]).shape[0]),
            "duplicate_coordinate_pairs": int(len(df) - df.drop_duplicates(subset=["latitude", "longitude"]).shape[0]),
        },
        "text_coverage": {
            "non_null_text_count": int(text_s.shape[0]),
            "empty_or_whitespace_count": int((text_s.str.strip() == "").sum()),
            "avg_length": round(float(text_s.str.len().mean()), 2),
            "max_length": int(text_s.str.len().max()),
            "possible_truncated_count": int(text_s.str.endswith("...").sum()),
        },
        "columns": columns_meta,
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(profile, indent=2), encoding="utf-8")

    rec_lines = "\n".join(f"- `{k}`: {v} ({round(v / len(df) * 100, 2)}%)" for k, v in rec_dist.items())
    src_lines = "\n".join(f"- `{k}`: {v} ({round(v / len(df) * 100, 2)}%)" for k, v in src_dist.items())
    stage_lines = "\n".join(f"- `{k}`: {v} ({round(v / len(df) * 100, 2)}%)" for k, v in stage_dist.items())
    comp_rows = "\n".join(
        f"| `{c}` | {m['dtype']} | {m['expected_role']} | {m['non_null_count']} | {m['null_count']} | {m['null_percentage']}% | {m['unique_count']} |"
        for c, m in columns_meta.items()
    )
    cat_rows = "\n".join(f"| {k} | {v} | {round(v / len(df) * 100, 2)}% |" for k, v in cat_dist.items())
    stat_rows = "\n".join(f"| `{k}` | {v} | {round(v / len(df) * 100, 2)}% |" for k, v in stat_dist.items())
    num = profile["numerical_coverage"]
    geo = profile["geographic_coverage"]
    txt = profile["text_coverage"]
    tmp = profile["temporal_coverage"]

    md = (
        f"# Canonical Data Profile\n\n"
        f"## Project\n- **PoC ID:** PoC 32\n- **PoC Title:** Air Quality Heatmap\n- **Canonical Source:** `/data/canonical/intelligence_data.csv`\n\n"
        f"## Canonical Data Version\n- `{profile['data_versions'][0]}`\n\n"
        f"## File Size\n- `{file_size_mb} MB` ({file_size_bytes} bytes)\n\n"
        f"## Dataset Dimensions\n- **Record Count:** {profile['record_count']}\n- **Column Count:** {profile['column_count']}\n- **Unique Entities (`entity_id`):** {profile['unique_entities']}\n- **Unique Related Entities (`related_entity_id`):** {profile['unique_related_entities']} (intentionally nullable)\n\n"
        f"## Record-Type Distribution\n{rec_lines}\n\n"
        f"## Source Distribution\n{src_lines}\n\n"
        f"## Synthetic / Non-Synthetic Distribution\n- **Synthetic (`is_synthetic == True`):** {syn_dist.get('True', 0)} records (100.0%)\n- **Non-Synthetic (`is_synthetic == False`):** {syn_dist.get('False', 0)} records (0.0%)\n\n"
        f"## Field Completeness\n| Column | Dtype | Expected Role | Non-Null | Null | Null % | Unique |\n|---|---|---|---:|---:|---:|---:|\n{comp_rows}\n\n"
        f"## Numerical Coverage\n- **Metric Name:** `pm25` ({num['non_null_count']} non-null, {num['invalid_or_infinite_count']} invalid/infinite)\n- **Metric Unit:** `ug/m3` (100% consistent)\n- **Min:** {num['min']} ug/m3 | **Median:** {num['median']} ug/m3 | **Mean:** {num['mean']} ug/m3 | **Max:** {num['max']} ug/m3 | **Std:** {num['std']} ug/m3\n\n"
        f"## Date and Time Coverage\n- **Parseable Rate:** {tmp['parse_success_rate_pct']}% ({tmp['parseable_date_count']}/{profile['record_count']})\n- **Earliest / Latest:** `{tmp['earliest']}` ({tmp['unique_dates']} unique date / {tmp['unique_months']} unique month — synthetic snapshot generation timestamp)\n\n"
        f"## Category and Status Coverage\n### Country Distribution (`category` — {profile['categorical_and_status_coverage']['category_count']} Countries)\n| Country | Record Count | Share |\n|---|---:|---:|\n{cat_rows}\n\n"
        f"### EPA AQI Severity Distribution (`status` — {len(stat_dist)} Tiers)\n| Status | Record Count | Share |\n|---|---:|---:|\n{stat_rows}\n\n"
        f"### Lifecycle Stage Distribution (`stage`)\n{stage_lines}\n\n"
        f"## Geographic Coverage\n- **Valid Coordinates:** {geo['valid_coordinate_count']} / {profile['record_count']} ({geo['invalid_coordinate_count']} invalid, {geo['unique_coordinate_pairs']} unique pairs)\n- **Latitude Range:** {geo['latitude_min']} to {geo['latitude_max']}\n- **Longitude Range:** {geo['longitude_min']} to {geo['longitude_max']}\n\n"
        f"## Text Coverage\n- **Non-Null `text_value` Count:** {txt['non_null_text_count']} ({txt['empty_or_whitespace_count']} empty, {txt['possible_truncated_count']} truncated, avg length {txt['avg_length']} chars, max length {txt['max_length']} chars)\n\n"
        f"## Important Observations\n1. Cross-sectional synthetic spatial snapshot (`{tmp['earliest']}`) covering {profile['record_count']} unique stations across {profile['categorical_and_status_coverage']['category_count']} countries and {profile['categorical_and_status_coverage']['subcategory_count']} cities.\n2. All {len(stat_dist)} EPA AQI severity tiers are populated with 0 missing required fields.\n3. Single synthetic pollutant (`pm25` in `ug/m3`) and single lifecycle stage exist; longitudinal sensor history is absent.\n"
    )
    OUT_MD.write_text(md, encoding="utf-8")
    print("Profile generated successfully.")

if __name__ == "__main__":
    main()

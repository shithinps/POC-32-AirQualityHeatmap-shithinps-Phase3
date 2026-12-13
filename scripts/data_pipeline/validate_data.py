import json
from pathlib import Path
import pandas as pd

DATA_DIR = Path("data")
CANONICAL = DATA_DIR / "canonical" / "intelligence_data.csv"
PUBLISHED = DATA_DIR / "published" / "intelligence_data.json"
MANIFEST = DATA_DIR / "manifest.json"
SCHEMA = DATA_DIR / "schema.json"
SAMPLE = DATA_DIR / "source-sample" / "source_sample.csv"
PROFILE = DATA_DIR / "quality" / "data_profile.json"
REPORT = DATA_DIR / "quality" / "validation_report.json"

MAX_DATA_MB = 10
MAX_FILE_MB = 5
MAX_ROWS = 10_000
MAX_COLS = 50

MANDATORY_COLUMNS = [
    "record_id", "record_type", "observed_at", "entity_id",
    "related_entity_id", "entity_name", "category", "subcategory",
    "status", "stage", "metric_name", "metric_value", "metric_unit",
    "text_value", "latitude", "longitude", "source_name",
    "source_record_id", "is_synthetic", "data_version",
]

def main():
    errors = []
    required_paths = [DATA_DIR / "README.md", MANIFEST, SCHEMA, SAMPLE, CANONICAL]
    for path in required_paths:
        if not path.exists():
            errors.append(f"Missing required path: {path}")

    total_bytes = sum(p.stat().st_size for p in DATA_DIR.rglob("*") if p.is_file())
    if total_bytes > MAX_DATA_MB * 1024 * 1024:
        errors.append("Total /data size exceeds 10 MB")

    row_count = 0
    col_count = 0
    if CANONICAL.exists():
        if CANONICAL.stat().st_size > MAX_FILE_MB * 1024 * 1024:
            errors.append("Canonical CSV exceeds 5 MB")
        df = pd.read_csv(CANONICAL)
        row_count = len(df)
        col_count = len(df.columns)

        if row_count > MAX_ROWS:
            errors.append("Canonical row count exceeds 10,000")
        if col_count > MAX_COLS:
            errors.append("Canonical column count exceeds 50")
        if list(df.columns[:len(MANDATORY_COLUMNS)]) != MANDATORY_COLUMNS:
            errors.append("Mandatory columns are missing or out of order")
        if df["record_id"].isna().any() or df["record_id"].duplicated().any():
            errors.append("record_id must be non-null and unique")
        for req in ["record_type", "source_name", "is_synthetic", "data_version"]:
            if df[req].isna().any():
                errors.append(f"{req} contains missing values")
        if not pd.api.types.is_numeric_dtype(df["metric_value"]):
            errors.append("metric_value must be numeric")

        profile = {
            "row_count": row_count,
            "column_count": col_count,
            "countries_count": int(df["category"].nunique()),
            "cities_count": int(df["subcategory"].nunique()),
            "aqi_status_distribution": df["status"].value_counts().to_dict(),
            "pm25_summary": {
                "min": round(float(df["metric_value"].min()), 2),
                "mean": round(float(df["metric_value"].mean()), 2),
                "median": round(float(df["metric_value"].median()), 2),
                "max": round(float(df["metric_value"].max()), 2),
            },
            "null_counts": df.isna().sum().to_dict(),
        }
        PROFILE.parent.mkdir(parents=True, exist_ok=True)
        PROFILE.write_text(json.dumps(profile, indent=2), encoding="utf-8")

    result = {
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "canonical_row_count": row_count,
        "canonical_column_count": col_count,
        "total_data_size_mb": round(total_bytes / 1024 / 1024, 4),
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(result, indent=2), encoding="utf-8")

    if errors:
        raise SystemExit("\n".join(errors))
    print("Canonical data validation passed (PASS)")

if __name__ == "__main__":
    main()

import json
import math
from datetime import datetime
from pathlib import Path
import pandas as pd

DATA_DIR = Path("data")
CANONICAL = DATA_DIR / "canonical" / "intelligence_data.csv"
PUBLISHED = DATA_DIR / "published" / "intelligence_data.json"
MANIFEST = DATA_DIR / "manifest.json"
SCHEMA = DATA_DIR / "schema.json"
SAMPLE = DATA_DIR / "source-sample" / "source_sample.csv"
SAMPLING_REPORT = DATA_DIR / "quality" / "sampling_report.md"
README = DATA_DIR / "README.md"
PROFILE = DATA_DIR / "quality" / "data_profile.json"
REPORT = DATA_DIR / "quality" / "validation_report.json"

MAX_DATA_MB = 10.0
MAX_FILE_MB = 5.0
MAX_ROWS = 10_000
MAX_COLS = 50

MANDATORY_COLUMNS = [
    "record_id", "record_type", "observed_at", "entity_id",
    "related_entity_id", "entity_name", "category", "subcategory",
    "status", "stage", "metric_name", "metric_value", "metric_unit",
    "text_value", "latitude", "longitude", "source_name",
    "source_record_id", "is_synthetic", "data_version",
]

def is_iso8601(val: str) -> bool:
    try:
        datetime.fromisoformat(str(val).replace("Z", "+00:00"))
        return True
    except ValueError:
        return False

def main():
    errors = []
    required_paths = [README, MANIFEST, SCHEMA, SAMPLE, CANONICAL, PUBLISHED, SAMPLING_REPORT]
    for path in required_paths:
        if not path.exists():
            errors.append(f"Missing required path: {path}")

    total_bytes = sum(p.stat().st_size for p in DATA_DIR.rglob("*") if p.is_file())
    if total_bytes > MAX_DATA_MB * 1024 * 1024:
        errors.append("Total /data size exceeds 10 MB")

    for p in [SAMPLE, CANONICAL, PUBLISHED]:
        if p.exists() and p.stat().st_size > MAX_FILE_MB * 1024 * 1024:
            errors.append(f"{p} exceeds 5 MB limit")

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
    schema = json.loads(SCHEMA.read_text(encoding="utf-8")) if SCHEMA.exists() else {}

    row_count = 0
    col_count = 0
    if CANONICAL.exists() and PUBLISHED.exists() and manifest and schema:
        df = pd.read_csv(CANONICAL)
        row_count = len(df)
        col_count = len(df.columns)

        # Row & column bounds
        if row_count == 0 or row_count > MAX_ROWS:
            errors.append(f"Invalid canonical row count: {row_count}")
        if col_count > MAX_COLS or list(df.columns[:len(MANDATORY_COLUMNS)]) != MANDATORY_COLUMNS:
            errors.append("Mandatory 20 canonical columns missing or out of order")

        # Schema fields, mandatory types & permitted values
        for col, rules in schema.items():
            if col not in df.columns:
                errors.append(f"Schema column missing from CSV: {col}")
                continue
            if rules.get("required") and df[col].isna().any():
                errors.append(f"Required column {col} contains nulls")
            if rules.get("unique") and df[col].duplicated().any():
                errors.append(f"Unique column {col} contains duplicates")
            allowed = rules.get("allowed_values")
            if allowed:
                invalid_vals = set(df[col].dropna().unique()) - set(allowed)
                if invalid_vals:
                    errors.append(f"Column {col} has disallowed values: {invalid_vals}")
            col_type = rules.get("type")
            if col_type == "number" and not pd.api.types.is_numeric_dtype(df[col]):
                errors.append(f"Column {col} must be numeric")
            if col_type == "boolean" and not pd.api.types.is_bool_dtype(df[col]):
                errors.append(f"Column {col} must be boolean")
            if col_type == "datetime":
                bad_dates = [v for v in df[col].dropna() if not is_iso8601(v)]
                if bad_dates:
                    errors.append(f"Column {col} has invalid ISO-8601 dates")

        # Range checks
        if ((df["latitude"].dropna() < -90) | (df["latitude"].dropna() > 90)).any():
            errors.append("latitude out of [-90, 90] bounds")
        if ((df["longitude"].dropna() < -180) | (df["longitude"].dropna() > 180)).any():
            errors.append("longitude out of [-180, 180] bounds")
        if (df["metric_value"].dropna() < 0).any():
            errors.append("metric_value contains negative values")

        # Manifest consistency & data_version checks
        expected_version = str(manifest.get("data_version", ""))
        if not expected_version or (df["data_version"].astype(str) != expected_version).any():
            errors.append("Canonical data_version does not match manifest.json")
        if int(manifest.get("canonical_record_count", -1)) != row_count:
            errors.append("Manifest canonical_record_count mismatch")
        if int(manifest.get("canonical_column_count", -1)) != col_count:
            errors.append("Manifest canonical_column_count mismatch")

        # Published JSON validity, parity, null handling & stale-output check
        try:
            pub_records = json.loads(PUBLISHED.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"Published JSON invalid: {exc}")
            pub_records = []

        if not isinstance(pub_records, list) or len(pub_records) != row_count:
            errors.append("Published JSON record count does not match canonical CSV")
        else:
            expected_records = json.loads(df.to_json(orient="records"))
            for idx, (rec, exp) in enumerate(zip(pub_records, expected_records)):
                if list(rec.keys()) != list(df.columns):
                    errors.append(f"Published JSON keys mismatch at row {idx}")
                    break
                if str(rec.get("data_version")) != expected_version:
                    errors.append(f"Stale data_version in published JSON at row {idx}")
                    break
                for k, v in rec.items():
                    if isinstance(v, float) and math.isnan(v):
                        errors.append(f"Invalid NaN found in published JSON at row {idx}, field {k}")
                        break
                if rec.get("related_entity_id") is not None:
                    errors.append("Null handling error: empty related_entity_id must serialize as JSON null")
                    break
                if rec != exp:
                    errors.append(f"Published JSON record value mismatch against canonical CSV at row {idx}")
                    break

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
        PROFILE.write_text(json.dumps(profile, indent=2), encoding="utf-8")

    result = {
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "canonical_row_count": row_count,
        "canonical_column_count": col_count,
        "total_data_size_mb": round(total_bytes / 1024 / 1024, 4),
    }
    REPORT.write_text(json.dumps(result, indent=2), encoding="utf-8")

    if errors:
        raise SystemExit("VALIDATION FAILED:\n" + "\n".join(errors))
    print("Canonical data validation passed (PASS)")

if __name__ == "__main__":
    main()

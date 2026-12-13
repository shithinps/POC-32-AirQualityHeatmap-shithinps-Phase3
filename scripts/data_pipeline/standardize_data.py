from pathlib import Path
import pandas as pd

INPUT = Path("data/source-sample/source_sample.csv")
OUTPUT = Path("data/canonical/intelligence_data.csv")
DATA_VERSION = "1.0.0"

MANDATORY_COLUMNS = [
    "record_id", "record_type", "observed_at", "entity_id",
    "related_entity_id", "entity_name", "category", "subcategory",
    "status", "stage", "metric_name", "metric_value", "metric_unit",
    "text_value", "latitude", "longitude", "source_name",
    "source_record_id", "is_synthetic", "data_version",
]

def normalize_slug(val: str) -> str:
    return str(val).strip().lower().replace(" ", "_").replace("-", "_")

def main():
    source = pd.read_csv(INPUT)
    n = len(source)

    raw_ids = source["id"] if "id" in source.columns else pd.Series([f"STN-{i+1:04d}" for i in range(n)])
    names = source["name"] if "name" in source.columns else (
        source["city"].astype(str) + " Monitoring Node " + (source.index + 1).astype(str)
        if "city" in source.columns else pd.Series([f"Monitoring Station {i+1}" for i in range(n)])
    )
    countries = source["country"] if "country" in source.columns else pd.Series(["global"] * n)
    cities = source["city"] if "city" in source.columns else pd.Series(["unknown"] * n)
    aqi_cat = source["aqi_category"] if "aqi_category" in source.columns else pd.Series(["moderate"] * n)
    pm25 = pd.to_numeric(source["pm25"] if "pm25" in source.columns else source.get("intensity"), errors="coerce")
    pm10 = pd.to_numeric(source["pm10"], errors="coerce") if "pm10" in source.columns else pd.Series([None] * n)
    pop = pd.to_numeric(source["population_exposed"], errors="coerce") if "population_exposed" in source.columns else pd.Series([None] * n)
    lat = pd.to_numeric(source["lat"] if "lat" in source.columns else source.get("latitude"), errors="coerce")
    lng = pd.to_numeric(source["lng"] if "lng" in source.columns else source.get("longitude"), errors="coerce")

    text_summary = [
        f"Station in {c}, {co}; AQI={cat}; PM10={p10 if pd.notna(p10) else 'N/A'} ug/m3; Est. exposed pop={int(po) if pd.notna(po) else 'N/A'}"[:500]
        for c, co, cat, p10, po in zip(cities, countries, aqi_cat, pm10, pop)
    ]

    canonical = pd.DataFrame({
        "record_id": [f"AQ-{i+1:05d}" for i in range(n)],
        "record_type": "measurement",
        "observed_at": "2026-12-13T00:00:00Z",
        "entity_id": raw_ids.astype(str),
        "related_entity_id": None,
        "entity_name": names.astype(str).str.slice(0, 500),
        "category": countries.map(normalize_slug),
        "subcategory": cities.map(normalize_slug),
        "status": aqi_cat.map(normalize_slug),
        "stage": "active_monitoring",
        "metric_name": "pm25",
        "metric_value": pm25.round(2),
        "metric_unit": "ug_m3",
        "text_value": text_summary,
        "latitude": lat.round(6),
        "longitude": lng.round(6),
        "source_name": "fetch_air_quality_generator",
        "source_record_id": raw_ids.astype(str),
        "is_synthetic": True,
        "data_version": DATA_VERSION,
    })

    canonical = canonical.reindex(columns=MANDATORY_COLUMNS)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    canonical.to_csv(OUTPUT, index=False, encoding="utf-8")
    print(f"Standardized {len(canonical)} canonical records to {OUTPUT}")

if __name__ == "__main__":
    main()

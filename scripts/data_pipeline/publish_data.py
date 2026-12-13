import json
from pathlib import Path
import pandas as pd

SOURCE = Path("data/canonical/intelligence_data.csv")
OUTPUT = Path("data/published/intelligence_data.json")
FRONTEND_PUBLIC = Path("frontend/public/data/intelligence_data.json")

def main():
    df = pd.read_csv(SOURCE)
    records = df.where(pd.notna(df), None).to_dict(orient="records")
    payload = json.dumps(records, ensure_ascii=False, separators=(",", ":"))

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(payload, encoding="utf-8")

    if Path("frontend/public").exists():
        FRONTEND_PUBLIC.parent.mkdir(parents=True, exist_ok=True)
        FRONTEND_PUBLIC.write_text(payload, encoding="utf-8")

    print(f"Published {len(records)} records to {OUTPUT}")

if __name__ == "__main__":
    main()

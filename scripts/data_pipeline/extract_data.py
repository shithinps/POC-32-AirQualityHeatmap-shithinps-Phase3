import json
import subprocess
import sys
from pathlib import Path
import pandas as pd

RAW_JSON = Path("data/air_quality_stations.json")
SAMPLE_OUT = Path("data/source-sample/source_sample.csv")

def main():
    if not RAW_JSON.exists():
        RAW_JSON.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([sys.executable, "fetch_air_quality.py"], check=True)

    with RAW_JSON.open("r", encoding="utf-8") as f:
        records = json.load(f)

    df = pd.DataFrame(records)
    SAMPLE_OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(SAMPLE_OUT, index=False, encoding="utf-8")
    print(f"Extracted {len(df)} rows and {len(df.columns)} columns to {SAMPLE_OUT}")

if __name__ == "__main__":
    main()

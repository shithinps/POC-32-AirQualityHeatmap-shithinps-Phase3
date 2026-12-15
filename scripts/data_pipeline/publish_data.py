import json
from pathlib import Path
import pandas as pd

df = pd.read_csv("data/canonical/intelligence_data.csv")
records = json.loads(df.to_json(orient="records"))
Path("data/published/intelligence_data.json").write_text(
    json.dumps(records, indent=2), encoding="utf-8"
)
print(f"Published {len(records)} records to data\\published\\intelligence_data.json")

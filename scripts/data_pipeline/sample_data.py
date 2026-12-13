from pathlib import Path
import pandas as pd

RANDOM_SEED = 42
MAX_ROWS = 10_000
SOURCE = Path("data/source-sample/source_sample.csv")
OUTPUT = Path("data/source-sample/source_sample.csv")

def main():
    df = pd.read_csv(SOURCE)
    strata = [c for c in ["country", "aqi_category"] if c in df.columns]

    if len(df) <= MAX_ROWS:
        sample = df.copy()
    elif strata:
        sample = (
            df.groupby(strata, dropna=False, group_keys=False)
            .apply(
                lambda g: g.sample(
                    n=max(1, round(len(g) / len(df) * MAX_ROWS)),
                    random_state=RANDOM_SEED,
                )
            )
            .head(MAX_ROWS)
            .reset_index(drop=True)
        )
    else:
        sample = df.sample(n=MAX_ROWS, random_state=RANDOM_SEED).reset_index(drop=True)

    sample.to_csv(OUTPUT, index=False, encoding="utf-8")
    print(f"Saved {len(sample)} stratified rows to {OUTPUT}")

if __name__ == "__main__":
    main()

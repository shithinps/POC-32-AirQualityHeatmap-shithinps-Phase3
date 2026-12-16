from pathlib import Path
import importlib.util
import json

SPEC = importlib.util.spec_from_file_location(
    "comparative_intelligence",
    Path("data-science/scripts/track-specific/comparative_intelligence.py"),
)
MOD = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MOD)


def main():
    df = MOD.load_and_validate_inputs("data/canonical/intelligence_data.csv")
    baseline = MOD.run_baseline(df)
    analysis = MOD.run_comparative_analysis(df, min_group_size=MOD.MIN_GROUP_SIZE)
    results, summary = MOD.build_standard_outputs(df, baseline, analysis)

    out_dir = Path("data-science/outputs")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "track_a_detailed_analysis.json").write_text(
        json.dumps({"baseline": baseline, "analysis": analysis}, indent=2),
        encoding="utf-8",
    )
    (out_dir / "intelligence_results.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (out_dir / "intelligence_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Track A executed successfully: {len(results)} structured results generated.")


if __name__ == "__main__":
    main()

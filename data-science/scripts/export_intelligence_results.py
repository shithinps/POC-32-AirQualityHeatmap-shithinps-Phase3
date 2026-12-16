from pathlib import Path
from datetime import datetime, timezone
import json

RESULTS_PATH = Path("data-science/outputs/intelligence_results.json")
SUMMARY_PATH = Path("data-science/outputs/intelligence_summary.json")
DATA_VERSION = "1.0.0"
METHOD_VERSION = "1.0.0"


def export_results(results: list[dict], summary: dict) -> None:
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for result in results:
        result["data_version"] = DATA_VERSION
        result["method_version"] = METHOD_VERSION
        result["generated_at"] = generated_at

    summary["data_version"] = DATA_VERSION
    summary["method_version"] = METHOD_VERSION
    summary["generated_at"] = generated_at
    summary["result_count"] = len(results)

    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_text(
        json.dumps(results, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    SUMMARY_PATH.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def main():
    results = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    export_results(results, summary)
    print(f"Exported {len(results)} results to {RESULTS_PATH} and summary to {SUMMARY_PATH}.")


if __name__ == "__main__":
    main()

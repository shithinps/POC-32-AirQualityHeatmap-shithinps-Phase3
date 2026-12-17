import json
import math
from pathlib import Path
from typing import Any

from .validators import IntelligenceContractError, QUALITY_STATUSES, validate_package

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUTS_DIR = REPO_ROOT / "data-science" / "outputs"
ALLOWED_SORT_FIELDS = {"priority_rank", "result_value", "result_id", "metric_name", "group_key", "result_category"}


class InvalidParameterError(ValueError):
    """Raised on invalid API query parameters."""


class ResultNotFoundError(KeyError):
    """Raised when a requested result_id does not exist."""


class IntelligenceService:
    def __init__(
        self,
        outputs_dir: Path | str | None = None,
        expected_data_version: str = "1.0.0",
        expected_method_version: str = "1.0.0",
        freshness_window_days: int = 30,
    ) -> None:
        self.outputs_dir = Path(outputs_dir) if outputs_dir else DEFAULT_OUTPUTS_DIR
        self.expected_data_version = expected_data_version
        self.expected_method_version = expected_method_version
        self.freshness_window_days = freshness_window_days

    def _read_json(self, filename: str) -> Any:
        path = self.outputs_dir / filename
        if not path.exists():
            raise IntelligenceContractError(f"Missing required intelligence source file: {filename}")
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise IntelligenceContractError(f"Invalid JSON in {filename}: {exc}") from exc

    def load_validated(self) -> dict[str, Any]:
        summary = self._read_json("intelligence_summary.json")
        results = self._read_json("intelligence_results.json")
        validation_metrics = self._read_json("validation_metrics.json")
        pkg = validate_package(
            summary=summary,
            results=results,
            validation_metrics=validation_metrics,
            expected_data_version=self.expected_data_version,
            expected_method_version=self.expected_method_version,
            freshness_window_days=self.freshness_window_days,
        )
        return pkg

    def build_metadata(self, pkg: dict[str, Any]) -> dict[str, Any]:
        summary = pkg["summary"]
        results = pkg["results"]
        vm = pkg["validation_metrics"]
        return {
            "project_id": summary["project_id"],
            "project_title": summary["project_title"],
            "approved_track": summary["approved_track"],
            "data_version": summary["data_version"],
            "method_version": summary["method_version"],
            "expected_data_version": self.expected_data_version,
            "expected_method_version": self.expected_method_version,
            "generated_at": summary["generated_at"],
            "results_generated_at": pkg["results_generated_at"],
            "quality_status": pkg["overall_quality_status"],
            "validation_result": vm.get("validation_result"),
            "result_count": len(results),
            "is_stale": pkg["is_stale"],
            "stale_reasons": pkg["stale_reasons"],
            "freshness_rule": f"Static snapshot window <= {pkg['freshness_window_days']} days with matching versions/timestamps",
            "age_days": pkg["age_days"],
            "source_files": [
                "data-science/outputs/intelligence_results.json",
                "data-science/outputs/intelligence_summary.json",
                "data-science/outputs/validation_metrics.json",
            ],
            "available_filters": {
                "result_types": sorted({r["result_type"] for r in results}),
                "metric_names": sorted({r["metric_name"] for r in results}),
                "result_categories": sorted({r["result_category"] for r in results if r["result_category"] is not None}),
                "quality_statuses": sorted({r["quality_status"] for r in results}),
            },
        }

    def get_summary(self) -> dict[str, Any]:
        pkg = self.load_validated()
        return {
            "metadata": self.build_metadata(pkg),
            "summary": pkg["summary"],
            "validation_metrics": pkg["validation_metrics"],
        }

    def get_metadata(self) -> dict[str, Any]:
        return self.build_metadata(self.load_validated())

    def get_health(self) -> dict[str, Any]:
        pkg = self.load_validated()
        return {
            "status": "ok" if pkg["validation_metrics"].get("validation_result") == "PASS" else "degraded",
            "data_version": pkg["summary"]["data_version"],
            "method_version": pkg["summary"]["method_version"],
            "result_count": len(pkg["results"]),
            "validation_result": pkg["validation_metrics"].get("validation_result"),
            "is_stale": pkg["is_stale"],
            "stale_reasons": pkg["stale_reasons"],
            "source_files_present": True,
        }

    def get_results(
        self,
        result_type: str | None = None,
        result_category: str | None = None,
        group_key: str | None = None,
        metric_name: str | None = None,
        entity_id: str | None = None,
        period_start: str | None = None,
        period_end: str | None = None,
        quality_status: str | None = None,
        search: str | None = None,
        page: int = 1,
        page_size: int = 25,
        sort_by: str = "priority_rank",
        sort_order: str = "asc",
    ) -> dict[str, Any]:
        if sort_by not in ALLOWED_SORT_FIELDS:
            raise InvalidParameterError(f"Unsupported sort_by '{sort_by}'. Allowed: {sorted(ALLOWED_SORT_FIELDS)}")
        if sort_order not in {"asc", "desc"}:
            raise InvalidParameterError("sort_order must be 'asc' or 'desc'")
        if quality_status and quality_status not in QUALITY_STATUSES:
            raise InvalidParameterError(f"Unsupported quality_status '{quality_status}'")
        if page < 1:
            raise InvalidParameterError("page must be >= 1")
        if page_size < 1 or page_size > 100:
            raise InvalidParameterError("page_size must be between 1 and 100")

        pkg = self.load_validated()
        items = list(pkg["results"])

        if result_type:
            items = [r for r in items if r["result_type"] == result_type]
        if result_category:
            items = [r for r in items if r["result_category"] == result_category]
        if metric_name:
            items = [r for r in items if r["metric_name"] == metric_name]
        if group_key:
            gk_lower = group_key.lower()
            items = [r for r in items if r["group_key"] and gk_lower in r["group_key"].lower()]
        if entity_id:
            items = [r for r in items if r["entity_id"] is not None and str(r["entity_id"]) == str(entity_id)]
        if period_start:
            items = [r for r in items if r["period_start"] and r["period_start"] >= period_start]
        if period_end:
            items = [r for r in items if r["period_end"] and r["period_end"] <= period_end]
        if quality_status:
            items = [r for r in items if r["quality_status"] == quality_status]
        if search:
            q = search.strip().lower()
            if q:
                items = [
                    r for r in items
                    if q in r["finding"].lower()
                    or q in (r["group_key"] or "").lower()
                    or q in r["result_id"].lower()
                    or q in r["metric_name"].lower()
                    or q in (r["result_category"] or "").lower()
                ]

        reverse = sort_order == "desc"

        def sort_key(row: dict[str, Any]):
            val = row.get(sort_by)
            is_none = val is None
            if sort_by in {"priority_rank", "result_value"}:
                return (is_none, 0 if is_none else val, row["result_id"])
            return (is_none, "" if is_none else str(val).lower(), row["result_id"])

        items.sort(key=sort_key, reverse=reverse)
        total_items = len(items)
        total_pages = math.ceil(total_items / page_size) if total_items > 0 else 0
        start = (page - 1) * page_size
        page_items = items[start : start + page_size]

        return {
            "metadata": self.build_metadata(pkg),
            "items": page_items,
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total_items": total_items,
                "total_pages": total_pages,
            },
            "filters_applied": {
                "result_type": result_type,
                "result_category": result_category,
                "group_key": group_key,
                "metric_name": metric_name,
                "entity_id": entity_id,
                "period_start": period_start,
                "period_end": period_end,
                "quality_status": quality_status,
                "search": search,
                "sort_by": sort_by,
                "sort_order": sort_order,
            },
        }

    def get_result_by_id(self, result_id: str) -> dict[str, Any]:
        pkg = self.load_validated()
        for row in pkg["results"]:
            if row["result_id"] == result_id:
                return {"metadata": self.build_metadata(pkg), "item": row}
        raise ResultNotFoundError(f"Intelligence result '{result_id}' not found")

    def get_breakdowns(self) -> dict[str, Any]:
        pkg = self.load_validated()
        detailed = self._read_json("track_a_detailed_analysis.json")
        weak_review = self._read_json("weak_case_review.json")
        vm = pkg["validation_metrics"]
        bc = vm.get("baseline_comparison", {})
        analysis = detailed.get("analysis", {})
        countries = analysis.get("country_comparisons", [])
        cities = analysis.get("city_comparisons", [])

        if not countries or not cities:
            raise IntelligenceContractError("Detailed Track A breakdowns missing country or city comparisons")
        if weak_review.get("data_version") != pkg["summary"]["data_version"]:
            raise IntelligenceContractError("weak_case_review.json data_version mismatch")
        if weak_review.get("method_version") != pkg["summary"]["method_version"]:
            raise IntelligenceContractError("weak_case_review.json method_version mismatch")
        if countries[0]["country"] != bc.get("top_country_by_mean"):
            raise IntelligenceContractError("Breakdown top country does not match validation_metrics")
        if cities[0]["city"] != bc.get("top_city_by_mean"):
            raise IntelligenceContractError("Breakdown top city does not match validation_metrics")

        return {
            "metadata": self.build_metadata(pkg),
            "baseline": detailed.get("baseline", {}),
            "baseline_comparison": bc,
            "ranking_stability": vm.get("ranking_stability", {}),
            "min_group_size_threshold": vm.get("min_group_size_threshold", analysis.get("min_group_size", 5)),
            "min_group_size_check": vm.get("min_group_size_check"),
            "country_comparisons": countries,
            "city_comparisons": cities,
            "status_comparisons": analysis.get("status_comparisons", []),
            "top_stations": analysis.get("top_stations", []),
            "bottom_stations": analysis.get("bottom_stations", []),
            "weak_cases": weak_review.get("weak_cases", []),
            "weak_cases_reviewed_count": weak_review.get("weak_cases_reviewed_count", 0),
        }

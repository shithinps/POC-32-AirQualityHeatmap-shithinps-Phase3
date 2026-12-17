import csv
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

from backend.intelligence.service import IntelligenceService
from backend.intelligence.validators import IntelligenceContractError

REPO_ROOT = Path(__file__).resolve().parents[2]
POLICY_PATH = REPO_ROOT / "assistant" / "config" / "assistant_policy.json"
INTENTS_PATH = REPO_ROOT / "assistant" / "config" / "supported_intents.json"
CATALOG_PATH = REPO_ROOT / "assistant" / "config" / "query_catalog.json"
MANIFEST_PATH = REPO_ROOT / "data" / "manifest.json"
CANONICAL_CSV_PATH = REPO_ROOT / "data" / "canonical" / "intelligence_data.csv"

RECORD_ID_RE = re.compile(r"^AQ-\d{5}$")
CONTROL_CHAR_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def normalize_text(raw: str) -> str:
    decomposed = unicodedata.normalize("NFKD", raw or "")
    ascii_only = decomposed.encode("ascii", "ignore").decode("ascii").lower()
    cleaned = re.sub(r"[_\-]+", " ", ascii_only)
    return re.sub(r"\s+", " ", cleaned).strip()


def format_display(raw: str | None) -> str:
    if not raw:
        return "Unknown"
    if raw == "são_paulo":
        return "São Paulo"
    return " ".join(part.capitalize() for part in raw.split("_") if part)


def load_policy() -> dict[str, Any]:
    return json.loads(POLICY_PATH.read_text(encoding="utf-8"))


def load_supported_intents() -> dict[str, Any]:
    return json.loads(INTENTS_PATH.read_text(encoding="utf-8"))


def load_query_catalog() -> dict[str, Any]:
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def sanitize_untrusted_text(text: str | None, max_chars: int = 300) -> tuple[str, bool]:
    if not text:
        return "", False
    cleaned = CONTROL_CHAR_RE.sub(" ", str(text)).replace("\r", " ").replace("\n", " ")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    policy = load_policy()
    flagged = False
    for pattern in policy.get("disallowed_source_text_markers", []):
        if re.search(pattern, cleaned, flags=re.IGNORECASE):
            flagged = True
            cleaned = re.sub(pattern, "[untrusted directive ignored]", cleaned, flags=re.IGNORECASE)
    if len(cleaned) > max_chars:
        cleaned = cleaned[: max_chars - 3].rstrip() + "..."
    return cleaned, flagged


class AssistantDataRepository:
    def __init__(
        self,
        outputs_dir: Path | str | None = None,
        manifest_path: Path | str | None = None,
        canonical_csv_path: Path | str | None = None,
        expected_data_version: str | None = None,
        expected_method_version: str | None = None,
        freshness_window_days: int | None = None,
    ) -> None:
        policy = load_policy()
        self.policy = policy
        self.expected_data_version = expected_data_version or policy["expected_data_version"]
        self.expected_method_version = expected_method_version or policy["expected_method_version"]
        self.freshness_window_days = freshness_window_days if freshness_window_days is not None else policy["freshness_window_days"]
        self.intel = IntelligenceService(
            outputs_dir=outputs_dir,
            expected_data_version=self.expected_data_version,
            expected_method_version=self.expected_method_version,
            freshness_window_days=self.freshness_window_days,
        )
        self.manifest_path = Path(manifest_path) if manifest_path else MANIFEST_PATH
        self.canonical_csv_path = Path(canonical_csv_path) if canonical_csv_path else CANONICAL_CSV_PATH

    def load_bundle(self) -> dict[str, Any]:
        pkg = self.intel.load_validated()
        breakdowns = self.intel.get_breakdowns()
        metadata = breakdowns["metadata"]
        if not self.manifest_path.exists():
            raise IntelligenceContractError("Missing required data/manifest.json")
        manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        if manifest.get("data_version") != pkg["summary"]["data_version"]:
            raise IntelligenceContractError(
                f"manifest.json data_version ({manifest.get('data_version')}) != summary ({pkg['summary']['data_version']})"
            )
        return {
            "pkg": pkg,
            "metadata": metadata,
            "summary": pkg["summary"],
            "results": pkg["results"],
            "validation_metrics": pkg["validation_metrics"],
            "breakdowns": breakdowns,
            "manifest": manifest,
        }

    def lookup_canonical_record(self, record_id: str) -> dict[str, Any] | None:
        if not RECORD_ID_RE.match(record_id or ""):
            raise ValueError("Invalid record_id format; expected AQ-00001 style identifier.")
        if not self.canonical_csv_path.exists():
            return None
        max_excerpt = int(self.policy["limits"]["max_text_excerpt_chars"])
        with self.canonical_csv_path.open("r", encoding="utf-8", errors="replace", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get("record_id") == record_id:
                    excerpt, flagged = sanitize_untrusted_text(row.get("text_value"), max_excerpt)
                    return {
                        "record_id": row["record_id"],
                        "entity_id": row.get("entity_id"),
                        "entity_name": row.get("entity_name"),
                        "country": row.get("category"),
                        "city": row.get("subcategory"),
                        "status": row.get("status"),
                        "metric_name": row.get("metric_name"),
                        "metric_value": float(row["metric_value"]) if row.get("metric_value") not in (None, "") else None,
                        "metric_unit": row.get("metric_unit"),
                        "observed_at": row.get("observed_at"),
                        "is_synthetic": str(row.get("is_synthetic", "")).lower() == "true",
                        "data_version": row.get("data_version"),
                        "text_excerpt": excerpt,
                        "untrusted_text_flagged": flagged,
                    }
        return None

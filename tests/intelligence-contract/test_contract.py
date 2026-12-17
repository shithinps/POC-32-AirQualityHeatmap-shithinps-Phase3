import copy, json, unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from backend.intelligence.validators import IntelligenceContractError, validate_package


class TestIntelligenceContract(unittest.TestCase):
    def setUp(self):
        out = Path("data-science/outputs")
        self.summary = json.loads((out / "intelligence_summary.json").read_text(encoding="utf-8"))
        self.results = json.loads((out / "intelligence_results.json").read_text(encoding="utf-8"))
        self.vm = json.loads((out / "validation_metrics.json").read_text(encoding="utf-8"))

    def test_valid_package_passes(self):
        pkg = validate_package(self.summary, self.results, self.vm, "1.0.0", "1.0.0")
        self.assertEqual(len(pkg["results"]), self.summary["result_count"])
        self.assertFalse(pkg["is_stale"])
        self.assertEqual(pkg["summary"]["data_version"], "1.0.0")
        self.assertEqual(pkg["summary"]["method_version"], "1.0.0")

    def test_missing_mandatory_field_rejected(self):
        bad = copy.deepcopy(self.results)
        del bad[0]["finding"]
        with self.assertRaises(IntelligenceContractError):
            validate_package(self.summary, bad, self.vm)

    def test_duplicate_result_id_rejected(self):
        bad = copy.deepcopy(self.results)
        bad[1]["result_id"] = bad[0]["result_id"]
        with self.assertRaises(IntelligenceContractError):
            validate_package(self.summary, bad, self.vm)

    def test_version_mismatch_rejected(self):
        bad = copy.deepcopy(self.results)
        bad[0]["data_version"] = "9.9.9"
        with self.assertRaises(IntelligenceContractError):
            validate_package(self.summary, bad, self.vm)

    def test_summary_count_mismatch_rejected(self):
        bad_summary = copy.deepcopy(self.summary)
        bad_summary["result_count"] = 999
        with self.assertRaises(IntelligenceContractError):
            validate_package(bad_summary, self.results, self.vm)

    def test_unsupported_quality_status_rejected(self):
        bad = copy.deepcopy(self.results)
        bad[0]["quality_status"] = "trusted"
        with self.assertRaises(IntelligenceContractError):
            validate_package(self.summary, bad, self.vm)

    def test_stale_detection_on_expected_version_and_age(self):
        future = datetime.now(timezone.utc) + timedelta(days=45)
        pkg = validate_package(self.summary, self.results, self.vm, "2.0.0", "1.0.0", freshness_window_days=30, now_utc=future)
        self.assertTrue(pkg["is_stale"])
        self.assertGreaterEqual(len(pkg["stale_reasons"]), 2)


if __name__ == "__main__":
    unittest.main()

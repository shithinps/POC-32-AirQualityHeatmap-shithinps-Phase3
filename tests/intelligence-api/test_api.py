import json, tempfile, unittest
from pathlib import Path
from fastapi.testclient import TestClient
from backend.intelligence.service import IntelligenceService
from backend.intelligence.validators import IntelligenceContractError
import main


class TestIntelligenceAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(main.app)

    def test_health_and_metadata(self):
        h = self.client.get("/api/intelligence/health")
        self.assertEqual(h.status_code, 200)
        self.assertEqual(h.json()["status"], "ok")
        m = self.client.get("/api/intelligence/metadata")
        self.assertEqual(m.status_code, 200)
        self.assertEqual(m.json()["data_version"], "1.0.0")
        self.assertEqual(m.json()["result_count"], 45)

    def test_summary_and_breakdowns_match_verified_p03(self):
        s = self.client.get("/api/intelligence/summary")
        self.assertEqual(s.status_code, 200)
        bc = s.json()["validation_metrics"]["baseline_comparison"]
        b = self.client.get("/api/intelligence/breakdowns")
        self.assertEqual(b.status_code, 200)
        bdata = b.json()
        self.assertEqual(len(bdata["country_comparisons"]), 14)
        self.assertEqual(len(bdata["city_comparisons"]), 20)
        self.assertEqual(len(bdata["status_comparisons"]), 6)
        self.assertEqual(bdata["country_comparisons"][0]["country"], bc["top_country_by_mean"])
        self.assertEqual(bdata["baseline_comparison"]["equal_weighted_14_country_mean_pm25"], bc["equal_weighted_14_country_mean_pm25"])
        hz = [x for x in bdata["status_comparisons"] if x["status"] == "hazardous"][0]
        self.assertEqual(hz["record_count"], 0)

    def test_results_filter_sort_paginate_and_detail(self):
        r = self.client.get("/api/intelligence/results?metric_name=country_mean_pm25&sort_by=result_value&sort_order=desc&page=1&page_size=5")
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body["pagination"]["total_items"], 14)
        self.assertEqual(len(body["items"]), 5)
        self.assertGreaterEqual(body["items"][0]["result_value"], body["items"][1]["result_value"])
        rid = body["items"][0]["result_id"]
        d = self.client.get(f"/api/intelligence/results/{rid}")
        self.assertEqual(d.status_code, 200)
        self.assertEqual(d.json()["item"]["result_id"], rid)

    def test_invalid_params_and_missing_id(self):
        self.assertEqual(self.client.get("/api/intelligence/results?sort_by=invalid").status_code, 400)
        self.assertEqual(self.client.get("/api/intelligence/results?sort_order=up").status_code, 400)
        self.assertEqual(self.client.get("/api/intelligence/results?page=0").status_code, 400)
        self.assertEqual(self.client.get("/api/intelligence/results/RES-9999").status_code, 404)

    def test_missing_file_and_invalid_json_fail_safely(self):
        with tempfile.TemporaryDirectory() as tmp:
            svc = IntelligenceService(outputs_dir=tmp)
            with self.assertRaises(IntelligenceContractError):
                svc.load_validated()
            (Path(tmp) / "intelligence_summary.json").write_text("{bad json", encoding="utf-8")
            (Path(tmp) / "intelligence_results.json").write_text("[]", encoding="utf-8")
            (Path(tmp) / "validation_metrics.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(IntelligenceContractError):
                svc.load_validated()


if __name__ == "__main__":
    unittest.main()
